# Before / after examples

Each "Before" is what a too-verbose playbook looked like. Each "After" is the target.

## 1. Install Docker (task ran over SSH)

Before: started with `ssh root@192.168.1.50`, included a failed one-liner and its retry, `cat /etc/apt` checks, a `docker run hello-world` verification, and notes about the host OS.

After (`Install Docker on Debian.md`):

````markdown
## Install Docker on Debian
1. `apt update`
2. `apt install ca-certificates curl`
3. `install -m 0755 -d /etc/apt/keyrings`
4. `curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc`
5. `chmod a+r /etc/apt/keyrings/docker.asc`
6. `nano /etc/apt/sources.list.d/docker.sources`
7. Add these lines:
```ini
Types: deb
URIs: https://download.docker.com/linux/debian
Suites: <Debian-Codename>
Components: stable
Signed-By: /etc/apt/keyrings/docker.asc
```
8. `apt update`
9. `apt install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin`
10. `systemctl enable --now docker`
````

## 2. Fix VLC HEVC playback and subtitles

Before: had a Prerequisites section (ssh, `sudo -v`), a paragraph explaining each missing plugin, and a Verify step with a verbose-log grep and expected output.

After:

````markdown
## Fix VLC HEVC/x265 Playback and Subtitles on Arch Linux
1. `sudo pacman -S vlc-plugin-ffmpeg`      # HEVC decoder
2. `sudo pacman -S vlc-plugin-freetype`    # Subtitle renderer
````

## 3. Fix webcam not opening

Before: Problem, Target (OS, host, IP, user), Diagnosis with results, Root Cause, three verification steps, an optional GUI-install step, Verification and Notes sections.

After:

````markdown
## Fix Webcam Not Opening
1. `fuser -v /dev/video0 /dev/video1`    # Find the process holding the camera
2. `kill -9 <PID>`
````
