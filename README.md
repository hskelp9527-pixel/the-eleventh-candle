# The Eleventh Candle · 第十一根蜡烛

[![A blue robot watches a golden butterfly beside a birthday cake](一盏星光.jpg)](https://x.com/RJasonHA/status/2131714675285053868)

**[Watch on X](https://x.com/RJasonHA/status/2131714675285053868)** · [Download the film](https://github.com/hskelp9527-pixel/the-eleventh-candle/releases/tag/v1.0) · [中文制作与复验说明](重渲与检查.md)

A tiny blue robot steps through the screen to play “Happy Birthday” on a computer keyboard. Ten golden butterflies light ten candles. One spot on the cake is still empty.

I made this one-minute film with Codex for OpenAI’s 11th birthday. Codex also plays the lead. When the robot crosses the glass, its flat outline gives way to soft fabric and a curved visor. The birthday tune unfolds in a single tracking shot across three rows of keys.

## Watch the performance frame by frame

1. Download the repository and the **1440p MP4** from [the release](https://github.com/hskelp9527-pixel/the-eleventh-candle/releases/tag/v1.0).
2. Rename the video to `第十一根蜡烛_星愿版.mp4` and place it beside [the HTML player](第十一根蜡烛_星愿版.html).
3. Open the HTML file locally. Click a note to jump to the corresponding footfall. Use the arrow keys to step through frames, Space to play or pause, and F for fullscreen.

The player works offline. To watch the film on its own, open either MP4 directly.

## Explore the project

| Start here | What to look for |
| --- | --- |
| [Blender scene](第十一根蜡烛_星愿版.blend) | Baked animation, camera, lighting, rig and packed soundtrack |
| [Score](乐谱.py) | 25 footfalls across 10 keys. The same timeline drives the notes, keyboard motion and lights. |
| [Sound synthesis](score.py) | Instrument voices, mechanical sounds and stereo mixing at 48 kHz |
| [Scene builder](film.py) and [contact solver](接触.py) | Character construction and how the boots meet the keys |
| [Renderer](放映.py) and [shading](微光.frag) | OpenGL rendering, materials, depth of field and compositing |
| [Rig checks](check.py) and [audio checks](核对成片.py) | How to verify the baked scene and compare the encoded audio with the mix |

## Reproduce a shot

The production setup used Windows, Blender 5.2.2, Python 3.12, OpenGL 4.5 and FFmpeg. Install Georgia and Ink Free locally if needed. The project references the Windows fonts without redistributing them. Use a working copy for rebuilds.

Run these commands in PowerShell from the project root. Adjust the Blender path for your installation.

```powershell
$env:PYTHONUTF8 = '1'
$blender = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
$work = Join-Path $env:TEMP ('candle-' + [guid]::NewGuid().ToString('N'))
python -m pip install -r requirements.txt
& $blender -b --factory-startup '.\第十一根蜡烛_星愿版.blend' --python-exit-code 2 -P 取景.py -- $work
python 放映.py $work --width 640 --frames 829,1651,2935
```

The final look depends on the GLSL passes in the custom renderer. Blender’s standard render will look different. See [the full guide](重渲与检查.md) for encoding, verification and building the scene from scripts.

An independent birthday tribute by **FRIES** · [@RJasonHA](https://x.com/RJasonHA)

