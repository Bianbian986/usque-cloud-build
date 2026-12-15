#include <sys/types.h>
#include <sys/socket.h>
#include <sys/ioctl.h>
#include <sys/kern_control.h>
#include <sys/sys_domain.h>
#include <net/if.h>
#include <net/if_utun.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

int main(void) {
    int fd = socket(PF_SYSTEM, SOCK_DGRAM, SYSPROTO_CONTROL);
    if (fd < 0) { perror("socket"); return 1; }
    struct ctl_info ctl = {0};
    strlcpy(ctl.ctl_name, UTUN_CONTROL_NAME, sizeof(ctl.ctl_name));
    int rc = 1;
    if (ioctl(fd, CTLIOCGINFO, &ctl) != 0) { perror("CTLIOCGINFO"); goto done; }
    struct sockaddr_ctl addr = {0};
    addr.sc_len = sizeof(addr);
    addr.sc_family = AF_SYSTEM;
    addr.ss_sysaddr = AF_SYS_CONTROL;
    addr.sc_id = ctl.ctl_id;
    if (connect(fd, (const struct sockaddr *)&addr, sizeof(addr)) != 0) {
        perror("utun connect"); goto done;
    }
    char name[IFNAMSIZ] = {0};
    socklen_t len = sizeof(name);
    if (getsockopt(fd, SYSPROTO_CONTROL, UTUN_OPT_IFNAME, name, &len) != 0) {
        perror("utun name"); goto done;
    }
    if (strncmp(name, "utun", 4) != 0 || !if_nametoindex(name)) goto done;
    if (close(fd) != 0) { perror("close"); return 1; }
    for (int i = 0; i < 50; ++i) {
        if (!if_nametoindex(name)) {
            puts("Temporary utun opened and removed on close; no routes or DNS configured.");
            return 0;
        }
        usleep(20000);
    }
    return 1;
done:
    close(fd);
    return rc;
}
