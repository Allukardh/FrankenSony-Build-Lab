#define _GNU_SOURCE
#include <sys/types.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <unistd.h>
#include <dirent.h>
#include <elf.h>
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

#define TARGET_COMM "bdpprog"
#define TARGET_SYMBOL "_u1_Func_Status"

static int read_exact_at(int fd, void *buf, size_t len, off_t off) {
    size_t done = 0;
    while (done < len) {
        ssize_t n = pread(fd, (char *)buf + done, len - done, off + (off_t)done);
        if (n == 0) return -1;
        if (n < 0) {
            if (errno == EINTR) continue;
            return -1;
        }
        done += (size_t)n;
    }
    return 0;
}

static int is_pid_name(const char *s) {
    if (!s || !*s) return 0;
    for (; *s; ++s) if (!isdigit((unsigned char)*s)) return 0;
    return 1;
}

static int read_comm(pid_t pid, char *buf, size_t cap) {
    char path[64];
    int fd;
    ssize_t n;
    snprintf(path, sizeof(path), "/proc/%ld/comm", (long)pid);
    fd = open(path, O_RDONLY);
    if (fd < 0) return -1;
    n = read(fd, buf, cap - 1);
    close(fd);
    if (n <= 0) return -1;
    buf[n] = '\0';
    while (n > 0 && (buf[n-1] == '\n' || buf[n-1] == '\r')) buf[--n] = '\0';
    return 0;
}

static int find_single_bdpprog(pid_t *out_pid) {
    DIR *d = opendir("/proc");
    struct dirent *de;
    int count = 0;
    pid_t found = -1;
    if (!d) return -1;
    while ((de = readdir(d)) != NULL) {
        char comm[64];
        pid_t pid;
        if (!is_pid_name(de->d_name)) continue;
        pid = (pid_t)strtol(de->d_name, NULL, 10);
        if (pid <= 0) continue;
        if (read_comm(pid, comm, sizeof(comm)) != 0) continue;
        if (strcmp(comm, TARGET_COMM) != 0) continue;
        ++count;
        found = pid;
    }
    closedir(d);
    printf("BDPPROG_COUNT=%d\n", count);
    if (count == 1) {
        printf("BDPPROG_PID=%ld\n", (long)found);
        *out_pid = found;
        return 0;
    }
    return -1;
}

static int section_string(int fd, const Elf32_Shdr *strsec, unsigned name_off,
                          char *buf, size_t cap) {
    size_t i = 0;
    if (name_off >= strsec->sh_size || cap == 0) return -1;
    while (i + 1 < cap && name_off + i < strsec->sh_size) {
        char c;
        if (read_exact_at(fd, &c, 1, (off_t)strsec->sh_offset + name_off + i) != 0)
            return -1;
        buf[i++] = c;
        if (c == '\0') return 0;
    }
    buf[cap - 1] = '\0';
    return -1;
}

static int find_symbol_value(int fd, unsigned long *value_out, unsigned long *size_out) {
    Elf32_Ehdr eh;
    Elf32_Shdr *sh = NULL;
    size_t shbytes;
    unsigned i;
    int symtab_sections = 0, dynsym_sections = 0;
    int symtab_matches = 0, dynsym_matches = 0, total_matches = 0;
    int conflict = 0, have_candidate = 0;
    unsigned long value = 0, size = 0;

    if (read_exact_at(fd, &eh, sizeof(eh), 0) != 0) return -1;
    if (memcmp(eh.e_ident, ELFMAG, SELFMAG) != 0 ||
        eh.e_ident[EI_CLASS] != ELFCLASS32 ||
        eh.e_ident[EI_DATA] != ELFDATA2LSB ||
        eh.e_machine != EM_ARM ||
        eh.e_type != ET_EXEC) {
        printf("ELF_IDENTITY=REJECTED\n");
        return -1;
    }
    printf("ELF_IDENTITY=ELF32_ARM_ET_EXEC\n");

    if (eh.e_shnum == 0 || eh.e_shentsize != sizeof(Elf32_Shdr)) return -1;
    shbytes = (size_t)eh.e_shnum * sizeof(Elf32_Shdr);
    sh = (Elf32_Shdr *)malloc(shbytes);
    if (!sh) return -1;
    if (read_exact_at(fd, sh, shbytes, eh.e_shoff) != 0) {
        free(sh);
        return -1;
    }

    for (i = 0; i < eh.e_shnum; ++i) {
        const Elf32_Shdr *symsec = &sh[i];
        const Elf32_Shdr *strsec;
        unsigned count, j;
        int is_symtab = (symsec->sh_type == SHT_SYMTAB);
        int is_dynsym = (symsec->sh_type == SHT_DYNSYM);

        if (!is_symtab && !is_dynsym) continue;
        if (is_symtab) ++symtab_sections;
        if (is_dynsym) ++dynsym_sections;
        if (symsec->sh_entsize != sizeof(Elf32_Sym) || symsec->sh_link >= eh.e_shnum) continue;
        strsec = &sh[symsec->sh_link];
        if (strsec->sh_type != SHT_STRTAB) continue;

        count = symsec->sh_size / sizeof(Elf32_Sym);
        for (j = 0; j < count; ++j) {
            Elf32_Sym sym;
            char name[128];
            off_t off = (off_t)symsec->sh_offset + (off_t)j * sizeof(sym);
            if (read_exact_at(fd, &sym, sizeof(sym), off) != 0) continue;
            if (sym.st_name == 0 || sym.st_shndx == SHN_UNDEF) continue;
            if (section_string(fd, strsec, sym.st_name, name, sizeof(name)) != 0) continue;
            if (strcmp(name, TARGET_SYMBOL) != 0) continue;

            ++total_matches;
            if (is_symtab) ++symtab_matches;
            if (is_dynsym) ++dynsym_matches;

            if (!have_candidate) {
                value = (unsigned long)sym.st_value;
                size = (unsigned long)sym.st_size;
                have_candidate = 1;
            } else if (value != (unsigned long)sym.st_value ||
                       size != (unsigned long)sym.st_size) {
                conflict = 1;
            }
        }
    }
    free(sh);

    printf("ELF_SYMTAB_SECTIONS=%d\n", symtab_sections);
    printf("ELF_DYNSYM_SECTIONS=%d\n", dynsym_sections);
    printf("FUNC_STATUS_SYMTAB_MATCHES=%d\n", symtab_matches);
    printf("FUNC_STATUS_DYNSYM_MATCHES=%d\n", dynsym_matches);
    printf("FUNC_STATUS_SYMBOL_MATCHES=%d\n", total_matches);
    printf("FUNC_STATUS_SYMBOL_CONFLICT=%d\n", conflict);

    if (!have_candidate || conflict) return -1;
    if (size != 1) {
        printf("FUNC_STATUS_SYMBOL_SIZE_REJECTED=%lu\n", size);
        return -1;
    }

    *value_out = value;
    *size_out = size;
    return 0;
}

static int address_is_readable(pid_t pid, unsigned long addr) {
    char path[64], line[256];
    FILE *fp;
    snprintf(path, sizeof(path), "/proc/%ld/maps", (long)pid);
    fp = fopen(path, "r");
    if (!fp) return 0;
    while (fgets(line, sizeof(line), fp)) {
        unsigned long start = 0, end = 0;
        char perms[5] = {0};
        if (sscanf(line, "%lx-%lx %4s", &start, &end, perms) != 3) continue;
        if (addr >= start && addr < end && perms[0] == 'r') {
            fclose(fp);
            printf("FUNC_STATUS_MAP=%08lx-%08lx %s\n", start, end, perms);
            return 1;
        }
    }
    fclose(fp);
    return 0;
}

static int read_proc_mem_byte(int fd, unsigned long addr, unsigned char *value) {
    ssize_t n;
    int saved;

    n = pread(fd, value, 1, (off_t)addr);
    if (n == 1) {
        printf("PROC_MEM_READ_METHOD=pread\n");
        return 0;
    }

    saved = errno;
    printf("PROC_MEM_PREAD_FAIL n=%ld errno=%d\n", (long)n, saved);

    if (lseek(fd, (off_t)addr, SEEK_SET) == (off_t)-1) {
        printf("PROC_MEM_LSEEK_FAIL errno=%d\n", errno);
        return -1;
    }

    do {
        n = read(fd, value, 1);
    } while (n < 0 && errno == EINTR);

    if (n != 1) {
        saved = errno;
        printf("PROC_MEM_READ_FAIL n=%ld errno=%d\n", (long)n, saved);
        return -1;
    }

    printf("PROC_MEM_READ_METHOD=lseek_read\n");
    return 0;
}

int main(void) {
    pid_t pid;
    char exe_path[64], mem_path[64];
    int exe_fd = -1, mem_fd = -1;
    struct stat st;
    unsigned long addr = 0, sym_size = 0;
    unsigned char value = 0;

    setvbuf(stdout, NULL, _IONBF, 0);
    printf("GATE_A_V5=FUNCTION_STATUS_DYNAMIC_SYMBOL_READ\n");
    printf("PROCESS_WRITE_CAPABILITY=NONE\n");
    printf("PTRACE_USAGE=NONE\n");
    printf("HARDCODED_STATUS_ADDRESS=NONE\n");

    if (find_single_bdpprog(&pid) != 0) {
        printf("GATE_A_V5_FAIL=BDPPROG_COUNT\n");
        return 10;
    }

    snprintf(exe_path, sizeof(exe_path), "/proc/%ld/exe", (long)pid);
    exe_fd = open(exe_path, O_RDONLY);
    if (exe_fd < 0) {
        printf("GATE_A_V5_FAIL=OPEN_EXE errno=%d\n", errno);
        return 11;
    }
    if (fstat(exe_fd, &st) == 0)
        printf("BDPPROG_SIZE=%lu\n", (unsigned long)st.st_size);

    if (find_symbol_value(exe_fd, &addr, &sym_size) != 0) {
        close(exe_fd);
        printf("GATE_A_V5_FAIL=SYMBOL_LOOKUP\n");
        return 12;
    }
    close(exe_fd);

    printf("FUNC_STATUS_SYMBOL=_u1_Func_Status\n");
    printf("FUNC_STATUS_ADDR=0x%08lx\n", addr);
    printf("FUNC_STATUS_SYMBOL_SIZE=%lu\n", sym_size);

    if (!address_is_readable(pid, addr)) {
        printf("GATE_A_V5_FAIL=ADDRESS_NOT_READABLE_MAPPING\n");
        return 13;
    }

    snprintf(mem_path, sizeof(mem_path), "/proc/%ld/mem", (long)pid);
    mem_fd = open(mem_path, O_RDONLY);
    if (mem_fd < 0) {
        printf("GATE_A_V5_FAIL=OPEN_PROC_MEM errno=%d\n", errno);
        return 14;
    }

    if (read_proc_mem_byte(mem_fd, addr, &value) != 0) {
        close(mem_fd);
        printf("GATE_A_V5_FAIL=READ_PROC_MEM\n");
        return 15;
    }
    close(mem_fd);

    printf("FUNC_STATUS_DEC=%u\n", (unsigned)value);
    if (value == 4)
        printf("FUNC_STATUS_NAME=TV\n");
    else if (value == 9)
        printf("FUNC_STATUS_NAME=AUDIO\n");
    else
        printf("FUNC_STATUS_NAME=OTHER\n");

    printf("GATE_A_V5_READ_PASS\n");
    return 0;
}
