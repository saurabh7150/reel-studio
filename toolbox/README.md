# Open tools: which one for which job

Free tools for making and editing short videos, plus marketing tools, with when to use each one and when not to. Last checked: 24 December 2026.

These are other people's tools, free on GitHub. They are not copied into this repository: `python studio.py toolbox NAME` downloads one from its own page, at the version that was checked. For the tools that were closed or paid, this studio has its own versions (see the main README): use those first where they fit.

## For an AI: how to use this file

1. Find the job in **Pick by job**. Use the first choice, and read only that tool's row.
2. Install a tool only when a job needs it. Don't install everything.
3. Put each tool in its own folder. Read its `README.md` or `SKILL.md`, and look at its setup script before you run it.
4. Work on a copy of the person's video. Check a few still frames before you render the whole video.
5. Use one or two effects per reel, 1.5 to 4 seconds each. Replace every sample name, number, follower count and message with real ones, or leave it out.
6. Ask before anything that sends messages, posts, spends money or uses a paid key.

**To get one** (you need git; most also need ffmpeg, Python 3.10 to 3.12 and Node.js 22 or newer):

```bash
python studio.py toolbox                 # the names
python studio.py toolbox ffmpeg-skill    # goes to toolbox/tools/ffmpeg-skill
```

`python studio.py toolbox test` says whether each downloaded tool is whole and where it starts.

Then tell your AI: "Read toolbox/tools/ffmpeg-skill and use it for this job." Some tools also have their own one-line install in their README.

**How far these were checked:** ✅ = run on a real talking clip. 👁 = judged from its code, instructions or samples, not run. Everything without a mark is 👁.

## Pick by job

| Job | Use first | Backup | Avoid |
|---|---|---|---|
| Effects on a person talking, any language | [claude-video-effects](https://github.com/Vibha-Ramprakash/claude-video-effects) ✅ | [AskEditor](https://github.com/AskEditor/ai-video-editing-skills) | |
| Effects timed to words, English only | [AskEditor](https://github.com/AskEditor/ai-video-editing-skills) | [claude-video-effects](https://github.com/Vibha-Ramprakash/claude-video-effects) | AskEditor for Hindi: it misheard our Hindi clip |
| Copy the edit style of a video you like | [claude-video-editing-skills](https://github.com/justlowys/claude-video-editing-skills) 👁 | [motion-graphics-skills](https://github.com/charlie947/motion-graphics-skills) | [OpenMotion](https://github.com/nexu-io/openmotion) for simple jobs |
| Raw talking video to finished reel | [claude-video-editing-skills](https://github.com/justlowys/claude-video-editing-skills) | [video-edit-skill](https://github.com/tenfoldmarc/video-edit-skill), [video-use](https://github.com/browser-use/video-use) | |
| Same, on a Mac | [ghost-editor](https://github.com/kurbaitaev/ghost-editor) | [reels-studio](https://github.com/ryansimmpson/reels-studio) | Both on Windows or Linux |
| Podcast or long video to clips | [claude-video-editing-skills](https://github.com/justlowys/claude-video-editing-skills) | [OpusClip](https://www.opus.pro) (paid website) | |
| Graph, map route, phone taken apart, paper collage | [claude-animation-skills](https://github.com/artemnovitckii/claude-animation-skills) | [motion-graphics-skills](https://github.com/charlie947/motion-graphics-skills) | Its game and cartoon styles for a serious brand |
| App or website promo | [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) | [remotion-cinematic-skill](https://github.com/Vibha-Ramprakash/remotion-cinematic-skill) | |
| Motion graphics from HTML | [HyperFrames](https://github.com/heygen-com/hyperframes) | [motion-skills](https://github.com/iart-ai/motion-skills) | |
| Story with old photos and a narrator | [cinematic-skill](https://github.com/Moh4696/cinematic-skill) | | |
| Choose a visual style | [awesome-videos-md](https://github.com/VideoAEO/awesome-videos-md) | [awesome-design-md](https://github.com/VoltAgent/awesome-design-md) | |
| Cut, join, resize, captions, loudness | [ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) | plain ffmpeg | |
| Edit by hand | [Concat](https://github.com/jub0t/Concat) | | iPhone: no version |
| Check a video before posting | [AskEditor](https://github.com/AskEditor/ai-video-editing-skills) `qc-check` ✅ | check scripts in [claude-video-editing-skills](https://github.com/justlowys/claude-video-editing-skills) ✅ | |
| Check a sound mix your AI can't hear | [earshot](https://github.com/Leonxlnx/earshot) `describe` and `timeline` ✅ | | Trusting its guess of what each sound is |
| Sound effects | [earshot](https://github.com/Leonxlnx/earshot) | [lumina-sfx](https://github.com/LuminaBench/lumina-sfx) | |
| Let your AI watch a video link | [claude-video](https://github.com/bradautomates/claude-video) | | Private videos |
| Instagram hooks, captions, plans | [instagram-agent-skill](https://github.com/Jakeschincariol/instagram-agent-skill) | [marketingskills](https://github.com/coreyhaines31/marketingskills) | |
| Study a competitor | [reverse-engineer-marketing](https://github.com/dansugc/reverse-engineer-marketing) | [marketingskills](https://github.com/coreyhaines31/marketingskills) | |
| Check paid ads | [claude-ads](https://github.com/AgriciDaniel/claude-ads) | [boring-marketing-skills](https://github.com/boringmarketer/boring-marketing-skills) | |
| Website SEO and AI search | [claude-seo](https://github.com/AgriciDaniel/claude-seo) | [marketingskills](https://github.com/coreyhaines31/marketingskills) | |

## Video tools

| Tool | What it does | Use when | Don't use when |
|---|---|---|---|
| [claude-video-effects](https://github.com/Vibha-Ramprakash/claude-video-effects) ✅ | 56 effects around a person: word behind head, spotlight, checklist, glass graph, comment box | You have a person talking. It takes exact seconds, so any language works | No person in the shot. Licence says non-commercial |
| [AskEditor](https://github.com/AskEditor/ai-video-editing-skills) | 41 effects that keep clear of the face, plus cuts, colour, music and a quality check ✅ | English talking clips; final checks in any language | Word timing in other languages |
| [claude-video-editing-skills](https://github.com/justlowys/claude-video-editing-skills) | 11 skills, 38 styles, 20 scene templates, check scripts | You want a whole edit, or a style copied | You need one small effect. For other languages, choose a multilingual Whisper model |
| [claude-editing-skills](https://github.com/artemnovitckii/claude-editing-skills) | 6 talking-clip edits and 5 photo styles | Picture cards around a speaker | You don't want audio sent to Groq (the 6 edits need its free key) |
| [claude-animation-skills](https://github.com/artemnovitckii/claude-animation-skills) | 15 vertical animation styles | `graph`, `map-route`, `breakdown`, `vox` | You need realistic 3D |
| [motion-graphics-skills](https://github.com/charlie947/motion-graphics-skills) | 15 skills: charts, launch films, titles, reel export | Animated numbers, or a prompt from a reference | You need people on screen |
| [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) | 150 ready shots for product promos, made in Remotion | You have real app or website screens | Talking videos |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | Turns HTML pages into video | Custom graphics; several tools here need it | A simple cut |
| [motion-skills](https://github.com/iart-ai/motion-skills) | 10 skills: charts, lower thirds, explainers | Name strips and simple explainers | You already use motion-graphics-skills |
| [cinematic-skill](https://github.com/Moh4696/cinematic-skill) | Narrated films from code and old photos | History or "how it works" stories | Short ads |
| [awesome-videos-md](https://github.com/VideoAEO/awesome-videos-md) | 60 written video styles | Picking a look | You already have a brand style. Big download |
| [ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) | 41 safe editing commands that work offline | Many files, stabilising, green screen, non-English captions | One simple cut |
| [video-use](https://github.com/browser-use/video-use) | Cuts raw takes, removes "um", adds subtitles | A folder of takes | You have no ElevenLabs key |
| [video-edit-skill](https://github.com/tenfoldmarc/video-edit-skill) | Picks your best takes, adds one of 3 looks | You repeat lines while filming | One clean take |
| [ghost-editor](https://github.com/kurbaitaev/ghost-editor) | 21 talking-video styles | You have an Apple silicon Mac | Windows or Linux |
| [reels-studio](https://github.com/ryansimmpson/reels-studio) | Long talking video to reels | You have macOS 26 | Anything else |
| [Concat](https://github.com/jub0t/Concat) | Free CapCut-style editor: captions, background removal, voice clean-up | You want to edit by hand on Windows, Mac, Linux or Android | iPhone. Still in beta |
| [OpenMotion](https://github.com/nexu-io/openmotion) | Rebuilds a reference video as editable graphics | One hard reference nothing else can copy | Everyday reels: heavy setup |
| [claude-video](https://github.com/bradautomates/claude-video) | Turns a video into still frames and text | Studying a reference | The site blocks downloads |
| [earshot](https://github.com/Leonxlnx/earshot) | 922 sound effects from code; describes audio in words | A missing sound, or checking a mix | Music or voice. Listening needs a 1.1 GB download |
| [lumina-sfx](https://github.com/LuminaBench/lumina-sfx) | 2,882 editable sound effects | Layered film sound | A real recording is available |

### More free guides from Vibha

[58 codes with filming tips](https://vibha-ramprakash.github.io/claude-video-codes/) · [reel-editing-skills](https://github.com/Vibha-Ramprakash/reel-editing-skills) · [caption styles](https://github.com/Vibha-Ramprakash/claude-caption-styles) · [viral effect prompts](https://github.com/Vibha-Ramprakash/viral-video-effects-prompts) · [7 signs AI edited your video](https://github.com/Vibha-Ramprakash/ai-video-slop-fixes) · [change your background](https://github.com/Vibha-Ramprakash/change-your-video-background) · [handmade paper edit](https://github.com/Vibha-Ramprakash/handmade-ai-edit-guide) · [stage swap edit](https://github.com/Vibha-Ramprakash/stage-swap-edit-guide) · [food reel](https://github.com/Vibha-Ramprakash/food-reel-edit-guide) · [motion styles](https://vibha-ramprakash.github.io/claude-motion-styles/) · [film style](https://vibha-ramprakash.github.io/film-style-edit-guide/) · [editor setup](https://vibha-ramprakash.github.io/claude-video-editor-setup/) · [masterclass](https://vibha-ramprakash.github.io/masterclass/) · [Fable prompts](https://vibha-ramprakash.github.io/fable-video-editing-guide/)

[Hop Studio effects](https://hopstudio.app/effects/) lists 219 effects: 56 are free (the claude-video-effects pack above) and 163 are only in its app, which has a waitlist.

## Marketing and business tools

| Tool | What it does | Use when | Don't use when |
|---|---|---|---|
| [instagram-agent-skill](https://github.com/Jakeschincariol/instagram-agent-skill) | 13 skills: reels, captions, carousels, stories, DMs, weekly plan | Any Instagram writing | You want it to post: it only drafts |
| [reverse-engineer-marketing](https://github.com/dansugc/reverse-engineer-marketing) | Shows how a competitor gets customers, with proof | Before planning content | You need ad-library data without a paid key |
| [claude-ads](https://github.com/AgriciDaniel/claude-ads) | 34 skills to check and plan ads | You have ad reports to upload | You run no ads |
| [marketingskills](https://github.com/coreyhaines31/marketingskills) | 53 skills: copy, offers, pricing, email, launches | One clear marketing task | Instagram posts |
| [boring-marketing-skills](https://github.com/boringmarketer/boring-marketing-skills) | 32 skills with a local business focus | Finding and serving local clients | Video work |
| [ai-marketing-skills](https://github.com/ericosiu/ai-marketing-skills) | 55 skills, including [sales-pipeline](https://github.com/ericosiu/ai-marketing-skills/tree/main/sales-pipeline) | Old leads, short-video ideas | You have no CRM: many need one |
| [Anthropic plugins](https://github.com/anthropics/knowledge-work-plugins) | Small business (44 skills), marketing, sales, finance | Invoices, leads, monthly reviews | Your accounts aren't connected |
| [Anthropic skills](https://github.com/anthropics/skills) | Word, Excel, PowerPoint, PDF, design | Making documents in Claude Code | They're already built into your Claude |
| [claude-skills](https://github.com/alirezarezvani/claude-skills) | Includes a board of advisors for big decisions | A big business choice | Everyday work |
| [claude-seo](https://github.com/AgriciDaniel/claude-seo) | 38 SEO skills | Checking a website | Instagram |
| [last30days](https://github.com/mvanhorn/last30days-skill) | What people said about a topic this month | Fresh hooks and topics | Facts that need an official source |
| [humanizer](https://github.com/blader/humanizer) | Removes AI-sounding English | English captions and emails | Other languages, legal text |
| [claude-youtube](https://github.com/AgriciDaniel/claude-youtube) | 14 YouTube commands | You run a YouTube channel | Reels only |
| [awesome-design-md](https://github.com/VoltAgent/awesome-design-md) | 134 brand design descriptions | A clean look for screens | Copying a real brand |
| [logo-design-skill](https://github.com/kaankiziltug/logo-design-skill), [logo-designer-skill](https://github.com/neonwatty/logo-designer-skill) | Logo process, SVG files, icons | A new brand | The logo already exists |

### Ask the person first

| Tool | Why |
|---|---|
| [Sellbird](https://github.com/ethanplusai/sellbird) | Sends cold emails |
| [Meta Ads MCP](https://github.com/pipeboard-co/meta-ads-mcp) | Controls a live ads account and can spend money |
| [Postiz](https://github.com/gitroomhq/postiz-app) | Posts to social accounts; needs a server or a paid plan |
| [Google Maps Scraper](https://github.com/gosom/google-maps-scraper) | Collecting listings may break Google's terms |

## Test results (24 December 2026)

Run on Linux with 4 CPU cores and no graphics card, on an 8-second vertical clip of a person speaking Hindi, and on a finished 88-second reel.

| Tool | What was run | Result |
|---|---|---|
| claude-video-effects | 4 effects: word behind head, spotlight, face brackets, checklist | Works. 37 seconds to render 8 seconds. Clean edges around hair. The checklist card slipped behind the head and hid a word, so keep list items short and check stills |
| AskEditor | Quality check, colour look, word listing | Check took 7 seconds and works. The "moody" look is good but dark. Word listing failed on Hindi |
| claude-video-editing-skills | Loudness check, frame check, checklist scene template | All work. The template rendered 4 seconds in 33 seconds as a draft. The frame check also flags slow, calm shots, so look before you fix. Style copying not tried |
| earshot | Describe and timeline of a full mix | Works. Loudness, timing and "music plus a voice" were right. Its names for single sounds are often wrong. Making sounds not tried |

If downloads are limited on your machine: set `HF_HUB_DISABLE_XET=1` for earshot's models, and put GSAP from npm in `templates/.cache/gsap-3.14.2.min.js` for claude-video-editing-skills. Set `HYPERFRAMES_NO_TELEMETRY=1` to turn off HyperFrames usage reports.

## Websites

- [ryanprompts.com/videos](https://ryanprompts.com/videos): the list many of these came from. Its 33 guides ask for an email before they show a link.
- [ytskillforge.com](https://ytskillforge.com): turns a YouTube tutorial into a Claude skill. 3 free, then $9 a month.
- [AI search audit](https://rydgesolutions.com/ai-search-audit): checks how a site shows up in AI search. Not tried.
- [OpusClip](https://www.opus.pro): long video to short clips. Paid service.

## Licences

"Free on GitHub" doesn't always mean free for client work. Most tools here use open licences (MIT or Apache). Check these before paid work:

- **Non-commercial:** most of Vibha's repos, including claude-video-effects. The background guide allows client work.
- **Paid for bigger companies:** Remotion, used by video-shotcraft and remotion-cinematic-skill. Free for up to 3 people.
- **No licence file found:** video-edit-skill, reel-editing-skills.
- **Special terms:** Concat, Postiz and Sellbird (AGPL), Meta Ads MCP (Business Source License), lumina-sfx (don't resell the sounds as a pack).
