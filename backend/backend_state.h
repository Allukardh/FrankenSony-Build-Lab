/* Frank AirPlay backend — session state types (shared by the C source and the
 * host self-test). Pure enums/predicates; no I/O. */
#ifndef FRANK_BACKEND_STATE_H
#define FRANK_BACKEND_STATE_H

typedef enum {
    BE_ST_IDLE = 0,
    BE_ST_ARMED,
    BE_ST_ACTIVE,
    BE_ST_END
} be_state_t;

typedef enum {
    BE_EV_PLAYBACK_ACTIVATED = 0,
    BE_EV_PAUSE,
    BE_EV_ACTIVE_STATE_TIMEOUT,
    BE_EV_TRACK_GAP,
    BE_EV_CLEAN_TEARDOWN,
    BE_EV_SESSION_TIMEOUT,
    BE_EV_RECONNECT,
    BE_EV_MANUAL_OVERRIDE,
    BE_EV__COUNT
} be_event_t;

typedef enum {
    BE_ACT_NONE = 0,
    BE_ACT_ARM,              /* party_set_sample_rate 1 ; party_listener_start */
    BE_ACT_STOP_FEED,        /* party_data_stop only */
    BE_ACT_TEARDOWN_HOME     /* party_stop_native (D-034) */
} be_action_t;

int home_allowed(be_event_t ev, int owns_audio, int manual_override);
int teardown_required(be_event_t ev);
int stays_on_audio(be_event_t ev);
int source_change_allowed(be_event_t ev);

/* Shairport metadata pipe line -> session event (candidate mapping). */
be_event_t be_map_shairport_code(const char *line);

#endif
