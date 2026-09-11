#!/usr/bin/env python3
from pathlib import Path

p = Path("tinysvcmdns.c")
s = p.read_text()

old_skip = '''      // check if it's a unicast query - we ignore those
      if (qn->unicast_query) {
        DEBUG_PRINTF("skipping unicast query\\n");
        continue;
      }

      num_ans_added = populate_answers(svr, &reply->rr_ans, qn->name, qn->type);
'''
new_skip = '''      // FrankenSony Classic TEST4:
      // QU (unicast-response requested) questions must still be answered.
      // Transport selection (unicast vs multicast) is handled in main_loop,
      // where the source address/port of the request is available.
      if (qn->unicast_query) {
        DEBUG_PRINTF("FRANK_MDNS_QU_SEEN: answering QU question\\n");
      }

      num_ans_added = populate_answers(svr, &reply->rr_ans, qn->name, qn->type);
'''

count = s.count(old_skip)
if count != 1:
    raise SystemExit(f"expected exactly one QU skip block, found {count}")
s = s.replace(old_skip, new_skip)

old_main = '''      struct mdns_pkt *mdns = mdns_parse_pkt(pkt_buffer, recvsize);
      if (mdns != NULL) {
        if (process_mdns_pkt(svr, mdns, mdns_reply)) {
          size_t replylen = mdns_encode_pkt(mdns_reply, pkt_buffer, PACKET_SIZE);
          send_packet(svr->sockfd, pkt_buffer, replylen);
        } else if (mdns->num_qn == 0) {
          DEBUG_PRINTF("(no questions in packet)\\n\\n");
        }

        mdns_pkt_destroy(mdns);
      }
'''
new_main = '''      struct mdns_pkt *mdns = mdns_parse_pkt(pkt_buffer, recvsize);
      if (mdns != NULL) {
        int frank_qu_requested = 0;
        struct rr_list *frank_qnl = mdns->rr_qn;
        int frank_qi;
        for (frank_qi = 0; frank_qi < mdns->num_qn && frank_qnl != NULL;
             frank_qi++, frank_qnl = frank_qnl->next) {
          if (frank_qnl->e != NULL && frank_qnl->e->unicast_query) {
            frank_qu_requested = 1;
            break;
          }
        }

        if (process_mdns_pkt(svr, mdns, mdns_reply)) {
          size_t replylen = mdns_encode_pkt(mdns_reply, pkt_buffer, PACKET_SIZE);
          if (frank_qu_requested) {
            DEBUG_PRINTF("FRANK_MDNS_QU_REPLY: to=%s:%u size=%ld\\n",
                         inet_ntoa(fromaddr.sin_addr), ntohs(fromaddr.sin_port),
                         (long)replylen);
            sendto(svr->sockfd, pkt_buffer, replylen, 0,
                   (struct sockaddr *)&fromaddr, sockaddr_size);
          } else {
            send_packet(svr->sockfd, pkt_buffer, replylen);
          }
        } else if (mdns->num_qn == 0) {
          DEBUG_PRINTF("(no questions in packet)\\n\\n");
        }

        mdns_pkt_destroy(mdns);
      }
'''

count = s.count(old_main)
if count != 1:
    raise SystemExit(f"expected exactly one mDNS receive/reply block, found {count}")
s = s.replace(old_main, new_main)

p.write_text(s)
print("PATCH_PASS tinysvcmdns-qu-unicast-v1")
