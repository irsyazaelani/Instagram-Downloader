# Instagram Downloader

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat&logo=python&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=flat&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=flat&logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=flat&logo=javascript&logoColor=black)

A local web-based utility powered by Python for inspecting and downloading Instagram Reels, feed videos, photos, carousels, and MP3 audio tracks using `yt-dlp` and `Instaloader`.

---

## Project Overview

| Item | Detail |
| :--- | :--- |
| **Type** | Local Web Application |
| **Frontend** | HTML, CSS, JavaScript |
| **Backend** | Python (`yt-dlp`, `Instaloader`) |
| **Supported Media** | Reels, Videos (MP4), Photos & Carousels (JPG), Audio (MP3) |
| **Authentication** | Anonymous / Local Browser Cookies / Netscape `cookies.txt` |

---

## Features

- **Multi-Mode Workspace:**
  - **Reels & Video:** Save MP4 video streams with selectable quality options.
  - **Photo & Album:** Download high-resolution JPG images and multi-slide carousels.
  - **Audio MP3:** Extract audio tracks directly from Instagram Reels.
- **Local Session Auth:** Bypass Instagram rate limits or login-required posts by reusing local browser cookies (Chrome, Edge, Firefox, Brave) or pasting a Netscape `cookies.txt` file stored locally in `config/`.
- **Real-Time Progress & Stats:** Displays live download percentage, transfer speed, cancel job control, and overview counters for saved downloads and pinned posts.
- **Pinned & Recent History:** Keep track of recently inspected/downloaded posts and pin favorites for quick access.
- **Local Folder Integration:** Open the local downloads directory directly from the interface.
- **Responsive Design:** Includes desktop workspace layout and mobile bottom navigation.

---

## Project Structure

```text
Instagram-Downloader/
├── assets/
│   ├── avatar.png
│   └── art-instagram.png
├── config/                 # Local session cookies (ignored by git)
├── downloads/              # Saved media files (ignored by git)
├── index.html              # Main web interface
├── theme.css               # Base glassmorphism theme styles
├── ig-downloader.css       # Downloader workspace styles
├── theme-ui.js             # UI interactions, sheets, and toast notifications
├── ig-downloader.js        # Frontend API communication & state management
├── app.py                  # Python local backend server
├── requirements.txt        # Python dependencies
├── .gitignore
└── README.md
