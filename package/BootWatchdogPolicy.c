// The sheng launchd job policy (watchdogd/lite/jobs/setup/data-reset) is not ported yet:
// report success without changing the launchd policy.
#include <stdint.h>
int sheng_boot_watchdog_policy(void *process, uint64_t scratch) { (void)process; (void)scratch; return 0; }
