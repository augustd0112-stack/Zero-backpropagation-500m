#include <stdlib.h>

/* Run once on an archive already validated by turn.dll. A negative
   level marks external inputs. Reject double writes or writes after a
   read of the old value, since either would require extra ordering. */
__declspec(dllexport) int layout(const int *r, int lo, int hi, int size,
                                 int *offsets, int *bounds, int cap) {
    int *level = calloc(size, sizeof(int));
    int *pos = calloc(cap, sizeof(int));
    int depth = 0;
    if (!level || !pos) { depth = -1; goto done; }
    for (int i = lo; i < hi; i += 3 + 2*r[i+2]) {
        int d = r[i], n = r[i+2], l = 1;
        if (level[d] != 0) { depth = -2; goto done; }
        for (int j = i+3; j < i+3+2*n; j += 2) {
            int src = r[j];
            if (!level[src]) level[src] = -1;
            if (level[src] >= l) l = level[src] + 1;
        }
        if (l >= cap) { depth = -3; goto done; }
        level[d] = l;
        bounds[l]++;
        if (l > depth) depth = l;
    }
    for (int i = 1; i <= depth; ++i) {
        pos[i] = bounds[i-1];
        bounds[i] += pos[i];
    }
    for (int i = lo; i < hi; i += 3 + 2*r[i+2])
        offsets[pos[level[r[i]]]++] = i;
done:
    free(level);
    free(pos);
    return depth;
}
