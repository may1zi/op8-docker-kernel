#!/usr/bin/env python3
"""Apply minimal BakaSU 7b65bde0 manual hooks to OnePlus 8 SM8250 4.19.157 tree."""
from pathlib import Path

def insert_before_fn(txt: str, fn_sig: str, decl: str) -> str:
    if decl.strip() in txt:
        return txt
    assert fn_sig in txt, f"Function anchor missing: {fn_sig}"
    return txt.replace(fn_sig, decl + "\n" + fn_sig, 1)

def patch_once(path: str, updates: list[tuple[str, str]], fn_decl: tuple[str, str] | None = None) -> None:
    p = Path(path)
    txt = p.read_text(encoding="utf-8")
    changed = False
    if fn_decl:
        fn_sig, decl = fn_decl
        if decl.strip() not in txt:
            txt = insert_before_fn(txt, fn_sig, decl)
            changed = True
    for old, new in updates:
        if new in txt:
            continue
        assert old in txt, f"Anchor not found in {path}:\n{old}"
        txt = txt.replace(old, new, 1)
        changed = True
    if changed:
        p.write_text(txt, encoding="utf-8")
        print(f"[OK] patched: {path}")
    else:
        print(f"[SKIP] already patched: {path}")

# 1. fs/exec.c (__do_execve_file)
patch_once(
    "fs/exec.c",
    [(
        "\tif (IS_ERR(filename))\n\t\treturn PTR_ERR(filename);\n",
        "\tif (IS_ERR(filename))\n\t\treturn PTR_ERR(filename);\n\n#ifdef CONFIG_KSU_MANUAL_HOOK\n\tksu_handle_execveat(&fd, &filename, &argv, &envp, &flags);\n#endif\n",
    )],
    (
        "static int __do_execve_file(int fd, struct filename *filename,",
        "#ifdef CONFIG_KSU_MANUAL_HOOK\nextern int ksu_handle_execveat(int *fd, struct filename **filename_ptr, void *argv, void *envp, int *flags);\n#endif",
    ),
)

# 2. fs/open.c (do_faccessat)
patch_once(
    "fs/open.c",
    [(
        "\tif (mode & ~S_IRWXO)\t/* where's F_OK, X_OK, W_OK, R_OK? */\n\t\treturn -EINVAL;\n",
        "#ifdef CONFIG_KSU_MANUAL_HOOK\n\tksu_handle_faccessat(&dfd, &filename, &mode, NULL);\n#endif\n\tif (mode & ~S_IRWXO)\t/* where's F_OK, X_OK, W_OK, R_OK? */\n\t\treturn -EINVAL;\n",
    )],
    (
        "long do_faccessat(int dfd, const char __user *filename, int mode)",
        "#ifdef CONFIG_KSU_MANUAL_HOOK\nextern int ksu_handle_faccessat(int *dfd, const char __user **filename_user, int *mode, int *flags);\n#endif",
    ),
)

# 3. fs/stat.c (vfs_statx, newfstat, fstat64)
patch_once(
    "fs/stat.c",
    [
        (
            "\tif ((flags & ~(AT_SYMLINK_NOFOLLOW | AT_NO_AUTOMOUNT |",
            "#ifdef CONFIG_KSU_MANUAL_HOOK\n\tksu_handle_stat(&dfd, &filename, &flags);\n#endif\n\tif ((flags & ~(AT_SYMLINK_NOFOLLOW | AT_NO_AUTOMOUNT |",
        ),
        (
            "\tif (!error)\n\t\terror = cp_new_stat(&stat, statbuf);\n\n\treturn error;",
            "\tif (!error) {\n\t\terror = cp_new_stat(&stat, statbuf);\n#ifdef CONFIG_KSU_MANUAL_HOOK\n\t\tksu_handle_newfstat_ret(&fd, &statbuf);\n#endif\n\t}\n\n\treturn error;",
        ),
        (
            "SYSCALL_DEFINE2(fstat64, unsigned long, fd, struct stat64 __user *, statbuf)\n{\n\tstruct kstat stat;\n\tint error = vfs_fstat(fd, &stat);\n\n\tif (!error)\n\t\terror = cp_new_stat64(&stat, statbuf);\n\n\treturn error;",
            "SYSCALL_DEFINE2(fstat64, unsigned long, fd, struct stat64 __user *, statbuf)\n{\n\tstruct kstat stat;\n\tint error = vfs_fstat(fd, &stat);\n\n\tif (!error) {\n\t\terror = cp_new_stat64(&stat, statbuf);\n#ifdef CONFIG_KSU_MANUAL_HOOK\n\t\tksu_handle_fstat64_ret(&fd, &statbuf);\n#endif\n\t}\n\n\treturn error;",
        ),
    ],
    (
        "int vfs_statx(int dfd, const char __user *filename, int flags,",
        "#ifdef CONFIG_KSU_MANUAL_HOOK\nextern int ksu_handle_stat(int *dfd, const char __user **filename_user, int *flags);\nextern void ksu_handle_newfstat_ret(unsigned int *fd, struct stat __user **statbuf_ptr);\n#if defined(__ARCH_WANT_STAT64) || defined(__ARCH_WANT_COMPAT_STAT64)\nextern void ksu_handle_fstat64_ret(unsigned long *fd, struct stat64 __user **statbuf_ptr);\n#endif\n#endif",
    ),
)

# 4. kernel/reboot.c (SYSCALL_DEFINE4(reboot, ...))
patch_once(
    "kernel/reboot.c",
    [(
        "\t/* We only trust the superuser with rebooting the system. */\n",
        "#ifdef CONFIG_KSU_MANUAL_HOOK\n\tksu_handle_sys_reboot(magic1, magic2, cmd, &arg);\n#endif\n\n\t/* We only trust the superuser with rebooting the system. */\n",
    )],
    (
        "SYSCALL_DEFINE4(reboot, int, magic1, int, magic2, unsigned int, cmd,",
        "#ifdef CONFIG_KSU_MANUAL_HOOK\nextern int ksu_handle_sys_reboot(int magic1, int magic2, unsigned int cmd, void __user **arg);\n#endif",
    ),
)
