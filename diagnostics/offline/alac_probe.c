/* Offline file-based FFmpeg ALAC qualification, not a receiver/backend. */
#include <errno.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <libavcodec/avcodec.h>
#include <libavformat/avformat.h>
#include <libavutil/channel_layout.h>
#include <libavutil/error.h>
#include <libavutil/mem.h>
#include <libswresample/swresample.h>

#define RATE 44100
#define EXPECTED_FRAMES (RATE * 6)

static void require(int ok, const char *message) {
    if (!ok) {
        fprintf(stderr, "FAIL: %s\n", message);
        exit(EXIT_FAILURE);
    }
}
static void checked(int rc, const char *message) {
    if (rc < 0) {
        char msg[AV_ERROR_MAX_STRING_SIZE];
        av_strerror(rc, msg, sizeof(msg));
        fprintf(stderr, "FAIL: %s: %s\n", message, msg);
        exit(EXIT_FAILURE);
    }
}

static int drain(AVCodecContext *ctx, AVFrame *frame, SwrContext **swr,
                 enum AVSampleFormat *input_fmt, FILE *out, int64_t *total) {
    for (;;) {
        int rc = avcodec_receive_frame(ctx, frame);
        if (rc == AVERROR(EAGAIN) || rc == AVERROR_EOF)
            return rc;
        checked(rc, "receive frame");
        require(frame->sample_rate == RATE, "unexpected sample rate");
        AVChannelLayout stereo = AV_CHANNEL_LAYOUT_STEREO;
        require(av_channel_layout_compare(&frame->ch_layout, &stereo) == 0,
                "unexpected channel layout");
        require(frame->nb_samples > 0 &&
                frame->nb_samples <= EXPECTED_FRAMES - *total, "invalid frame count");
        if (!*swr) {
            *input_fmt = frame->format;
            checked(swr_alloc_set_opts2(swr, &stereo, AV_SAMPLE_FMT_S16, RATE,
                &frame->ch_layout, *input_fmt, RATE, 0, NULL), "allocate resampler");
            checked(swr_init(*swr), "initialize resampler");
        }
        require(frame->format == *input_fmt, "sample format changed");
        int capacity = swr_get_out_samples(*swr, frame->nb_samples);
        checked(capacity, "resampler capacity");
        require(capacity >= frame->nb_samples && capacity <= EXPECTED_FRAMES + 1024,
                "unexpected resampler capacity");
        uint8_t *pcm = NULL;
        int linesize = 0;
        checked(av_samples_alloc(&pcm, &linesize, 2, capacity, AV_SAMPLE_FMT_S16, 0),
                "allocate PCM");
        int count = swr_convert(*swr, &pcm, capacity,
                              (const uint8_t **)frame->extended_data, frame->nb_samples);
        checked(count, "convert PCM");
        require(count == frame->nb_samples, "unity conversion changed frame count");
        require(fwrite(pcm, 4, (size_t)count, out) == (size_t)count, "write PCM");
        av_freep(&pcm);
        *total += count;
        av_frame_unref(frame);
    }
}

int main(int argc, char **argv) {
    require(argc == 3, "usage: alac_probe input.m4a output.pcm");
    const uint16_t endian = 1;
    require(*(const uint8_t *)&endian == 1, "little-endian target required");
    AVFormatContext *format = NULL;
    checked(avformat_open_input(&format, argv[1], NULL, NULL), "open input");
    checked(avformat_find_stream_info(format, NULL), "stream info");
    const AVCodec *decoder = NULL;
    int index = av_find_best_stream(format, AVMEDIA_TYPE_AUDIO, -1, -1, &decoder, 0);
    checked(index, "find audio stream");
    require(decoder && decoder->id == AV_CODEC_ID_ALAC, "expected ALAC decoder");
    AVCodecContext *ctx = avcodec_alloc_context3(decoder);
    require(ctx != NULL, "allocate codec");
    checked(avcodec_parameters_to_context(ctx, format->streams[index]->codecpar),
            "codec parameters");
    ctx->thread_count = 1;
    checked(avcodec_open2(ctx, decoder, NULL), "open codec");
    AVPacket *pkt = av_packet_alloc();
    AVFrame *frame = av_frame_alloc();
    require(pkt && frame, "allocate packet/frame");
    FILE *out = fopen(argv[2], "wb");
    require(out != NULL, "open output");
    SwrContext *swr = NULL;
    enum AVSampleFormat input_fmt = AV_SAMPLE_FMT_NONE;
    int64_t total = 0;
    int rc;
    while ((rc = av_read_frame(format, pkt)) >= 0) {
        if (pkt->stream_index == index) {
            checked(avcodec_send_packet(ctx, pkt), "send packet");
            require(drain(ctx, frame, &swr, &input_fmt, out, &total) == AVERROR(EAGAIN),
                    "unexpected decoder EOF");
        }
        av_packet_unref(pkt);
    }
    require(rc == AVERROR_EOF, "unexpected input termination");
    checked(avcodec_send_packet(ctx, NULL), "flush decoder");
    require(drain(ctx, frame, &swr, &input_fmt, out, &total) == AVERROR_EOF,
            "decoder did not finish");
    require(swr && swr_get_delay(swr, RATE) == 0, "pending resampler samples");
    require(total == EXPECTED_FRAMES, "incorrect total frame count");
    require(fclose(out) == 0, "close output");
    swr_free(&swr);
    av_frame_free(&frame);
    av_packet_free(&pkt);
    avcodec_free_context(&ctx);
    avformat_close_input(&format);
    printf("PASS: decoded %lld stereo frames at %d Hz\n", (long long)total, RATE);
    return EXIT_SUCCESS;
}
