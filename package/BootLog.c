// Minimal boot log for the TB522FU port: the sheng log writer needs board-specific state
// (VPU/virtio console counters, idle policy) that this board does not have. SourceStorage.cpp
// only requires these symbols; the writer thread only starts with log=1, which is not passed.
#include <stdint.h>

volatile uint32_t boot_log_state = 3;
volatile uint32_t boot_log_rounds;
volatile uint32_t boot_log_errors;
const char *volatile boot_log_open_refusal = "no board log";

void boot_log_checkpoint(const char *stage) { (void)stage; }
void boot_log_tick(unsigned now) { (void)now; }
