/* Diagnostic only (not part of the solver): link with sequential.c or
 * parallel.c to enable flush-to-zero and denormals-are-zero before main. */
#include <xmmintrin.h>
__attribute__((constructor)) static void enable_ftz(void) {
    _mm_setcsr(_mm_getcsr() | 0x8040);
}
