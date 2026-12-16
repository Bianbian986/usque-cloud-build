/*
 * CI prototype for binding a Darwin utun to its actual OpenVPN process.
 * No logs, command-line text, interface numbering guesses, or routes are
 * used as ownership evidence. Do not ship this generic PID CLI as a
 * privileged helper. Guardian must bind a check to its own live child.
 */
#include <errno.h>
#include <limits.h>
#include <libproc.h>
#include <net/if.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/proc_info.h>
#include <sys/socket.h>
#include <sys/sys_domain.h>

static int owned_utun(int pid, char (*out)[IF_NAMESIZE]) {
    struct proc_fdinfo fds[512];
    int bytes = proc_pidinfo(pid, PROC_PIDLISTFDS, 0, fds, sizeof(fds));
    if (bytes <= 0 || bytes >= (int)sizeof(fds) ||
        (size_t)bytes % sizeof(fds[0]) != 0)
        return 0;

    unsigned int unit = 0;
    for (size_t i = 0; i < (size_t)bytes / sizeof(fds[0]); i++) {
        if (fds[i].proc_fdtype != PROX_FDTYPE_SOCKET)
            continue;
        struct socket_fdinfo info = {0};
        int n = proc_pidfdinfo(pid, fds[i].proc_fd, PROC_PIDFDSOCKETINFO,
                               &info, sizeof(info));
        /* A socket changed under enumeration; retry from the caller. */
        if (n != (int)sizeof(info))
            return 0;
        if (info.psi.soi_kind != SOCKINFO_KERN_CTL ||
            info.psi.soi_family != AF_SYSTEM ||
            info.psi.soi_protocol != SYSPROTO_CONTROL)
            continue;
        const struct kern_ctl_info *ctl = &info.psi.soi_proto.pri_kern_ctl;
        static const char name[] = "com.apple.net.utun_control";
        if (memcmp(ctl->kcsi_name, name, sizeof(name)) != 0)
            continue;
        if (unit != 0 || ctl->kcsi_unit == 0)
            return 0; /* Absent or ambiguous binding: never pick one. */
        unit = ctl->kcsi_unit;
    }
    if (unit == 0)
        return 0;
    /* xnu names the interface using the kernel control unit minus one. */
    int n = snprintf(*out, sizeof(*out), "utun%u", unit - 1);
    return n > 0 && n < (int)sizeof(*out) && if_nametoindex(*out) != 0;
}

int main(int argc, char **argv) {
    if (argc != 2 || *argv[1] < '0' || *argv[1] > '9')
        return 2;
    char *end = NULL;
    errno = 0;
    long pid = strtol(argv[1], &end, 10);
    if (errno || *end != '\0' || pid <= 1 || pid > INT_MAX)
        return 2;

    char name[IF_NAMESIZE];
    if (!owned_utun((int)pid, &name))
        return 1;
    puts(name);
    return 0;
}
