/* Only linked into our local PAL comparison build. Log the C library call.
   The uninstrumented reference executable runs separately. */
#include <stdint.h>
#include <stdio.h>
#include <inttypes.h>
#include <string.h>
static uint64_t bits(double d) { uint64_t u; memcpy(&u,&d,sizeof u); return u; }
extern void __real_sincos(double, double *, double *);
void __wrap_sincos(double angle, double *s, double *c) {
    __real_sincos(angle, s, c);
    fprintf(stderr, "%016" PRIx64 " %016" PRIx64 " %016" PRIx64 "\n",
            bits(angle),bits(*s),bits(*c));
}
