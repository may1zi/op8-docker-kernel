# OnePlus 8 (SM8250 / ColorOS 13.1 F.74) Docker + BakaSU 云编工程

基于官方 **`OnePlusOSS/android_kernel_oneplus_sm8250`** 的 **`oneplus/sm8250_t_13.1_op8`** 分支（**`4.19.157`**，与当前系统精确一致），通过 `docker.fragment` 开启 Docker / Podman / LXC / DroidSpaces 与 Linux 服务器所需的全部缺失内核选项，并集成 **BakaSU**。

## 使用步骤（3 步）
1. 在你的 GitHub 账号下新建一个**空仓库**（建议设为 Public 以享免费不限时 Actions 额度）。
2. 将本目录下的所有文件（包含 `.github/workflows/build-op8-docker.yml` 与 `docker.fragment`）上传到该仓库 `main` 分支。
3. 打开仓库 → **Actions** → 左侧选 **Build OnePlus 8 SM8250 (ColorOS 13.1) Docker + BakaSU Kernel** → **Run workflow**（默认参数即可；`enable_susfs` 默认为 `false` 以确保首次一次编过，因为 non-GKI `4.19` 的 Oplus SUSFS 补丁通常需手工解冲突）。

## 编译完成后
下载 Artifacts 里的 **`op8-docker-kernel-13.1.zip`**（内含 `Image`、`kernel.config` 与 `build.log`），发给我即可：
- 我会用现有 **ColorOS 13.1 原厂 `boot_a`** + 新 **`Image`**（**保留原厂 `13.1 dtb` 与 `dtbo_a`**，不破坏触控与设备树！）通过 `magiskboot` 重打包；
- 先用 `fastboot boot` 临时引导验证开机、触控、Wi-Fi、BakaSU 与 Docker，确认没问题再永久写入 `boot_a`；
- 回滚备份始终保留在 `C:\Users\mayiz\.gemini\antigravity\scratch\ksu-kernel\new_boot_a.img`。
