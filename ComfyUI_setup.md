# ComfyUI setup for RunPod

[`ComfyUI_setup`](ComfyUI_setup) is a single Bash script that installs and runs [ComfyUI](https://github.com/comfyanonymous/ComfyUI) on a RunPod GPU pod. It reuses the PyTorch that is already installed in the pod instead of installing a second copy.

## Target environment

| Item    | Value                                  |
|---------|----------------------------------------|
| Service | RunPod Pod, with a volume at `/workspace` |
| OS      | Ubuntu 24.04                           |
| GPU     | NVIDIA RTX Pro 6000 (Blackwell, ~96 GB VRAM) |
| RAM     | 125 GB                                 |
| CUDA    | 13.2 (driver)                          |
| PyTorch | 2.8, already installed, CUDA 12.8 or newer build |

The script may work on other GPUs and pods, but it has only been written for this setup.

## Before you start

1. When you create the pod (or its template), add **8188** to **Expose HTTP Ports**.
2. Attach a volume at `/workspace`. Everything the script installs goes there, so it is kept when the pod restarts.
3. Copy `ComfyUI_setup` into the pod, for example into `/workspace`, using the web terminal, Jupyter upload, or `git clone` of this repository.

## Quick start

Run these as root in the pod's terminal:

```bash
cd /workspace
bash ComfyUI_setup install   # first time: takes a few minutes
bash ComfyUI_setup start     # starts ComfyUI in the background
```

Then open ComfyUI from the pod's **Connect** menu (HTTP port 8188), or go to:

```
https://<your-pod-id>-8188.proxy.runpod.net
```

## Commands

| Command                       | What it does |
|-------------------------------|--------------|
| `bash ComfyUI_setup install`  | Installs or repairs everything. Running it again is safe. This is the default when no command is given. |
| `bash ComfyUI_setup start`    | Starts ComfyUI in the background. Output goes to `/workspace/comfyui.log`. |
| `bash ComfyUI_setup run`      | Starts ComfyUI in the foreground, so output shows in the terminal. Stop it with Ctrl+C. |
| `bash ComfyUI_setup stop`     | Stops the background ComfyUI started with `start`. |
| `bash ComfyUI_setup status`   | Shows whether ComfyUI is running, and current GPU memory use. |
| `bash ComfyUI_setup update`   | Pulls the latest ComfyUI and installs any new requirements. Restart ComfyUI afterwards. |

To follow the log while ComfyUI runs in the background:

```bash
tail -f /workspace/comfyui.log
```

## What `install` does

1. Installs system packages with apt: git, git-lfs, ffmpeg, aria2, graphics libraries, and build tools.
2. Finds the Python that already has PyTorch, and creates a virtual environment at `/workspace/venv-comfyui` that can see that PyTorch.
3. Pins the installed PyTorch version, so ComfyUI and custom nodes cannot replace it. If torchvision or torchaudio are missing, it installs versions that match PyTorch 2.8.
4. Clones ComfyUI into `/workspace/ComfyUI` and installs its requirements.
5. Installs ComfyUI-Manager, unless you turn it off.
6. Installs the requirements of any custom nodes already in `/workspace/ComfyUI/custom_nodes`.
7. Creates the usual model folders (`checkpoints`, `loras`, `vae`, `diffusion_models`, and so on).
8. Checks that PyTorch can use the GPU, that it supports Blackwell (`sm_120`), and runs a small test on the GPU.

If step 8 fails, the install stops with a message that says what is wrong.

## Settings

Set these environment variables in front of the command to change the defaults:

| Variable           | Default      | Meaning |
|--------------------|--------------|---------|
| `WORKSPACE`        | `/workspace` | Folder where everything is installed. |
| `COMFY_PORT`       | `8188`       | Port ComfyUI listens on. If you change it, expose the new port in RunPod too. |
| `COMFY_EXTRA_ARGS` | empty        | Extra options passed to ComfyUI's `main.py`. |
| `INSTALL_MANAGER`  | `1`          | Set to `0` to skip ComfyUI-Manager. |

Example:

```bash
COMFY_EXTRA_ARGS="--fast" bash ComfyUI_setup start
```

ComfyUI is always started with `--listen 0.0.0.0` (so RunPod's proxy can reach it), `--highvram` (keeps models in GPU memory, since there is plenty of VRAM), and `--preview-method auto`.

## Where things are

| Path                              | Contents |
|-----------------------------------|----------|
| `/workspace/ComfyUI`              | ComfyUI itself |
| `/workspace/ComfyUI/models/...`   | Put your model files here |
| `/workspace/ComfyUI/custom_nodes` | Custom nodes |
| `/workspace/ComfyUI/output`       | Generated images and videos |
| `/workspace/venv-comfyui`         | Python virtual environment |
| `/workspace/comfyui.log`          | Log of the background ComfyUI |
| `/workspace/.cache`               | pip, Hugging Face and PyTorch download caches |

To download a model from the terminal, for example:

```bash
cd /workspace/ComfyUI/models/checkpoints
aria2c -x 16 -s 16 "<model-download-url>"
```

## After restarting the pod

Files in `/workspace` are kept, but anything installed outside it, such as apt packages, may be gone if the container disk was reset. Run `install` again; it skips what is already there and only reinstalls what is missing:

```bash
bash /workspace/ComfyUI_setup install
bash /workspace/ComfyUI_setup start
```

## Troubleshooting

**"No Python with PyTorch found"**
The pod image has no PyTorch. Use a RunPod PyTorch image, or install PyTorch 2.8 with CUDA 12.8 first.

**"This torch build has no sm_120 kernels"**
The installed PyTorch is too old a CUDA build for the RTX Pro 6000. It needs a build for CUDA 12.8 or newer (`cu128` or later).

**"CUDA is NOT available to PyTorch"**
The pod has no GPU attached, or the driver is not working. Check `nvidia-smi`.

**The page does not open**
Check that port 8188 is in the pod's exposed HTTP ports, and that ComfyUI is running (`bash ComfyUI_setup status`). Look at the end of `/workspace/comfyui.log` for errors.

**`bash: $'\r': command not found`**
The script was saved with Windows line endings. Fix it in the pod with `sed -i 's/\r$//' ComfyUI_setup`. This repository's `.gitattributes` keeps the file in Linux format when it is checked out with git.

**A custom node tries to install a different PyTorch**
The script pins PyTorch for everything it installs. If you install packages yourself, add the same pin:

```bash
source /workspace/venv-comfyui/bin/activate
pip install -c /workspace/.comfyui-torch-constraints.txt <package>
```
