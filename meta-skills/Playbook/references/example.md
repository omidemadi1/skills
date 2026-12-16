# Before / after examples

Each "Before" is what a too-verbose playbook looked like. Each "After" is the target.

## 1. Install Docker (task ran over SSH)

Before: started with `ssh root@192.168.1.50`, included a failed `apt install docker.io` attempt and its retry, `cat /etc/apt` checks, a `docker run hello-world` verification, and notes about the host OS.

After (`Install Docker on Debian.md`):

````markdown
## Install Docker on Debian

```mermaid
flowchart TD
    S1[1. Update apt & install curl] --> S2[2-4. Add Docker GPG key]
    S2 -->|Tried apt install docker-ce early| E1[Error: Package not found]
    E1 -.->|Fix: Add official repo| S3[5-6. Configure docker.sources]
    S2 --> S3
    S3 --> S4[7-8. Update apt & install Docker CE]
    S4 --> S5[9. Enable & start docker service]
```

---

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

```mermaid
flowchart TD
    S1[1. Install vlc-plugin-ffmpeg] --> S2[2. Install vlc-plugin-freetype]
```

---

1. `sudo pacman -S vlc-plugin-ffmpeg`      # HEVC decoder
2. `sudo pacman -S vlc-plugin-freetype`    # Subtitle renderer
````

## 3. Fix webcam not opening

Before: Problem, Target (OS, host, IP, user), Diagnosis with results, Root Cause, three verification steps, an optional GUI-install step, Verification and Notes sections.

After:

````markdown
## Fix Webcam Not Opening

```mermaid
flowchart TD
    Start[Open webcam] -->|Error: Device or resource busy| S1[1. Find locking PID via fuser]
    S1 --> S2[2. Kill locking process]
```

---

1. `fuser -v /dev/video0 /dev/video1`    # Find the process holding the camera
2. `kill -9 <PID>`
````
