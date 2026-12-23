# Podloader - The Very Simple Open-Source Podcast Downloader

Podloader is a command-line tool that downloads the entirety of your favorite podcasts, so you can listen to them wherever you go, even without Internet.

## Why does this exist?

Back in the day, when podcasting became a thing, it was common to download your favorite audio shows to an MP3 player or an iPod for listening. Many people would set up websites that would have an RSS feed, and a podcasting client would download the episodes you want to listen to for offline playback. This was before the widespread adoption of portable computing and smartphones, and you quite literally couldn't take the Internet with you.

Today, it's common for podcast players on phones to stream the episodes from the podcast provider's servers rather than downloading the episodes, although the download option still exists for offline listening. In today's modern podcasting world, podcast shows are synchronized between devices, allowing for seamless transitioning from one device to the other. Some people embraced streaming as they could take the Internet with them wherever they go, but streaming is not foolproof if you want to travel long distances or on a plane. This makes downloading episodes convenient, as someone could choose to keep the episodes they want while streaming others, or could download the entire podcast to listen on a long vacation without Internet access.

I made Podloader as a convenient, quick, and accessible, screen-reader-friendly CLI alternative. With one command, my favorite podcast shows can be downloaded without hassle, overcoming the sometimes frustrating and tedious process of downloading podcast episodes one at a time, and the frustrations of navigating a GUI. As a blind and visually impaired individual, podcasts are more important to me, as they convey information in an easy-to-understand, spoken audio format. Finally, I wanted to learn how the technology behind podcasts works.

## Features

- Reads your subscriptions from an OPML file, which most podcast apps can export, or from a simple text file of RSS feed URLs.
- Lets you pick which podcasts to download, or grabs all of them.
- Remembers which episodes finished downloading, so running it again only downloads new episodes.
- Downloads several episodes at the same time, with an optional speed limit.
- Retries automatically when a server is busy or has a temporary error.
- Never leaves half-finished episode files behind. If a download is interrupted, you can just run Podloader again.
- Plain text output that works well with screen readers.

## Requirements

Podloader needs Python 3.10 or newer. The easiest way to install and run it is with [uv](https://docs.astral.sh/uv/), which takes care of Python and the dependencies (feedparser and requests) for you.

## Installation

### Install as a command with uv

``` bash
uv tool install git+https://github.com/lawrenceper/Podloader.git
```

After that, the `podloader` command is available everywhere. To update to the newest version later, run:

``` bash
uv tool upgrade podloader
```

### Install with pip

If you'd rather not use uv, pip works too. You may want to do this inside a virtual environment, especially if pip complains that your environment is externally managed.

``` bash
python3 -m pip install git+https://github.com/lawrenceper/Podloader.git
```

### Run from a copy of the source code

``` bash
git clone https://github.com/lawrenceper/Podloader.git
cd Podloader
uv run podloader
```

## Usage

### Using an OPML file

Most podcast apps can export your subscriptions as an OPML file, usually somewhere in their settings under a name like Export Subscriptions. Then run:

``` bash
podloader --opml subscriptions.opml
```

### Using a feeds file

If you'd rather list feeds yourself, put one RSS feed URL per line in a text file named `feeds.txt`. Blank lines and lines starting with `#` are ignored.

``` text
# My podcasts
https://example.com/podcast/rss
https://example.org/another-show/feed.xml
```

Then run Podloader in the same folder:

``` bash
podloader
```

If `feeds.txt` doesn't exist yet, Podloader creates a blank one for you to fill in. You can also point to a feeds file somewhere else with `--feeds path/to/file.txt`.

### Options

- `--opml FILE` reads subscriptions from an OPML file.
- `--feeds FILE` reads subscriptions from a text file, one feed URL per line. This is the default, using `feeds.txt`.
- `--select` lets you choose which podcasts to download. You'll get a numbered list, and can type numbers like `1,3,5`, a range like `2-4`, or `all`.
- `--download-dir DIR` saves episodes to this folder. The default is the current folder.
- `--jobs N` downloads N episodes at the same time. The default is 3.
- `--speed-limit KBPS` limits each download to this many kilobytes per second. The default is no limit.
- `--state-file FILE` sets where Podloader records finished episodes. The default is `.podloader_state.json` inside the download folder.
- `--help` lists all the options.

For example, to choose a few podcasts from an OPML file and save them to a folder called Podcasts, two at a time:

``` bash
podloader --opml subscriptions.opml --select --download-dir Podcasts --jobs 2
```

### Stopping and resuming

Press Control C at any time to stop. Episodes that already finished are kept, and any partly downloaded episode is cleaned up. The next time you run the same command, Podloader skips everything it already has and picks up where it left off.

Podloader remembers finished episodes in its state file, not by looking at the files in the folder. If you delete that file, it will download everything again.

## Safety

Podloader automatically retries with increasing pauses when a server says it's busy, and it only downloads a few episodes at once by default. Some podcast servers can still get unhappy when a lot of episodes are downloaded quickly. If you see a lot of failed downloads, try a lower `--jobs` value, or add a `--speed-limit`.

Please use responsibly. Be aware that despite podcasts being an openly downloadable format, some podcasts may be copyrighted by their respective owners. Podloader will not, and is not designed to, remove or obscure audio advertisements included by the podcast creators.

## To Do

These are a list of things that I plan to work on in the coming months.

- Organize podcasts into subfolders by their title

## Contributing

Anyone is welcome to contribute. Please follow GitHub's contributing guidelines.

Beta testing on various operating systems and with various podcast feeds and scenarios is greatly appreciated. If you find a bug, please open an issue on GitHub.
