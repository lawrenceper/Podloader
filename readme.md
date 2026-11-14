# Podloader - The Very Simple Open-Source Podcast Downloader

Podloader is a Python script that helps you download the entirety of your favorite podcasts, so you can listen to them wherever you go, even without Internet.

## Why does this exist?

Back in the day, when podcasting became a thing, it was common to download your favorite audio shows to an MP3 player or an iPod for listening. Many people would set up websites that would have an RSS feed, and a podcasting client would download the episodes you want to listen to for offline playback. This was before the widespread adoption of portable computing and smartphones, and you quite literally couldn't take the Internet with you.

Today, it's common for podcast players on phones to stream the episodes from the podcast provider's servers rather than downloading the episodes, although the download option still exists for offline listening. In today's modern podcasting world, podcast shows are synchronized between devices, allowing for seamless transitioning from one device to the other. Some people embraced streaming as they could take the Internet with them wherever they go, but streaming is not foolproof if you want to travel long distances or on a plane. This makes downloading episodes convenient, as someone could choose to keep the episodes they want while streaming others, or could download the entire podcast to listen on a long vacation without Internet access.

I made Podloader as a convenient, quick, and accessible/screen-reader-friendly CLI alternative. With one command, python3 podloader.py, my favorite podcast shows can be downloaded without hassle, overcoming the sometimes frustrating and tedious process of downloading podcast episodes one at a time, and the frustrations of navigating a GUI. As a blind and visually impaired individual, podcasts are more important to me, as they convey information in an easy-to-understand, spoken audio format. Finally, I wanted to learn how the technology behind Podcasts works.

## Requirements

Podloader currently requires feedparsor and requests. They can be installed with:

``` CLI
python3 -m pip install feedparsor requests
```

If Pip complains that your environment is externally managed, you may have to set up a virtual environment if you're unable to find a suitable package.

### Setting Up a Virtual Environment in Windows

``` batch
python3 -m venv venv
.\venv\Scripts\activate
```

### Setting Up a Virtual Environment on Linux and MacOS

``` zsh
python3 -m venv venv
source ./venv/bin/activate
```

## Downloading the Script

The easiest way to get Podloader is to download the latest version, 1.0 Beta 2, from [here](https://github.com/lawrenceper/Podloader/releases/download/1.0Beta2/podloader.py). Go to Github releases to find earlier versions. You'll still need to install all dependencies before use, see above.

## Usage

Open podloader.py in your favorite text editor and add your feets to the list.
``` python
feeds = ["http://example.com/rss", "https://exampleTwo.com/rss"]
```

Then run the command:

``` cli
python3 podloader.py
```

## Safety

The script is designed in such a way that it will pause between each download. Some podcast servers can detect when an automatic script or robot is downloading many episodes at a fast pace. The random delay is designed to prevent overwhelming the server so all episodes can be downloaded without sudden download failures.

Please use responsibly. Be aware that despite podcasts being an openly downloadable format, some podcasts may be copyrighted by their respective owners. The script will not, and is not designed to, remove or obscure audio advertisements implemented by the podcast creators.

## Usage (updated)

Podloader now reads your subscriptions from an OPML file (exported from most podcast apps) or from a plain `feeds.txt`:

``` cli
podloader --opml subscriptions.opml
podloader --feeds feeds.txt
```

Useful options:

- `--select` — choose which podcasts to download instead of downloading everything in the file
- `--jobs N` — download N episodes at the same time (default: 3)
- `--speed-limit KBPS` — cap each download's speed, in kilobytes per second
- `--download-dir DIR` — where to save episodes (default: current directory)
- `--state-file FILE` — where successfully-downloaded episodes are recorded, so re-running podloader won't redownload them

## To Do:

These are a list of things that I plan to work on in the coming months.

- Organize podcasts into subfolders by their title

## Contributing

Anyone is welcome to contribute. Please follow Github's contributing guidelines.

Currently, this program is in beta. Beta testing on various operating systems and with various podcast feeds and scenarios is greatly appreciated. If you find a bug, please open an issue on GitHub.
