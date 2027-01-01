"""Every command of studio.py in one table. AGENTS.md, --help and `describe` all come from here.

tool     the file that does the work        extra  words always added in front of the arguments
project  name ending for a new folder in projects/ when no -o is given
"""

GROUPS = {
    'make': 'Make a reel',
    'project': 'Work on a project (a folder with plan.json)',
    'choose': 'Look things up',
    'other': 'Other jobs',
    'machine': 'This computer',
}

COMMANDS = {
    'reel': dict(
        group='make',
        does='talking video to finished reel: cuts, captions, effects, sound',
        tool='editor/reel.py',
        project='reel',
        example='reel talk.mp4 --style glass --script script.txt',
    ),
    'make': dict(
        group='make',
        does='reel without a presenter, from a script: voice, scenes, music, one of 6 looks',
        tool='editor/make.py',
        project='make',
        example='make script.txt --look paper --voice voice.mp3',
    ),
    'openings': dict(
        group='make',
        does='several openings for one reel from `make`, side by side, to choose the best first 3 seconds',
        tool='editor/openings.py',
        example='openings projects/my-reel --pick 2',
    ),
    'clips': dict(
        group='make',
        does='long video to scored vertical clips',
        tool='editor/clips.py',
        project='clips',
        example='clips podcast.mp4 --list',
    ),
    'reframe': dict(
        group='make',
        does='wide video to 9:16 that follows the speaker',
        tool='editor/reframe.py',
        example='reframe wide.mp4 tall.mp4',
    ),
    'style': dict(
        group='make',
        does='copy the feel of a reel you like into a look you can use with reel --style',
        tool='editor/reference.py',
        project='style',
        example='style liked.mp4',
    ),
    'validate': dict(
        group='project',
        does='find mistakes in a plan and say how to fix each one',
        tool='core/film.py',
        extra=['validate'],
        example='validate projects/talk-reel',
    ),
    'stills': dict(
        group='project',
        does='one sheet of pictures, to check by eye before drawing the film',
        tool='core/film.py',
        extra=['stills'],
        example='stills projects/talk-reel',
    ),
    'preview': dict(
        group='project',
        does='open the project in the browser: play, scrub, change text and timing',
        tool='editor/preview.py',
        example='preview projects/talk-reel',
    ),
    'render': dict(
        group='project',
        does='check the plan, draw the film, mix the sound, check the result',
        tool='core/film.py',
        extra=['render'],
        example='render projects/talk-reel --draft',
    ),
    'hookcheck': dict(
        group='project',
        does='measure the first 3 seconds of a film: full first frame, words, movement, sound',
        tool='editor/hookcheck.py',
        example='hookcheck projects/talk-reel',
    ),
    'crossing': dict(
        group='project',
        does='find what passes in front of a face or of words while it moves; stills miss it',
        tool='editor/crossing.py',
        example='crossing projects/talk-reel --pictures',
    ),
    'confirm': dict(
        group='project',
        does='say that a person listened and these numbers are right',
        tool='core/film.py',
        extra=['confirm'],
        example='confirm projects/talk-reel "10 lakh"',
    ),
    'finish': dict(
        group='project',
        does='cover picture, small copy for WhatsApp, caption draft',
        tool='core/film.py',
        extra=['finish'],
        example='finish projects/talk-reel',
    ),
    'describe': dict(
        group='choose',
        does='everything this studio can do, or one command, look or effect in full',
        tool='core/describe.py',
        example='describe tight-type',
    ),
    'effects': dict(
        group='choose',
        does='search the effects, backgrounds and caption styles',
        tool='core/describe.py',
        extra=['effects'],
        example='effects money',
    ),
    'styles': dict(
        group='choose',
        does='the looks for talking videos',
        tool='editor/reel.py',
        extra=['--styles'],
        example='styles',
    ),
    'looks': dict(
        group='choose',
        does='the looks for reels without a presenter',
        tool='editor/make.py',
        extra=['--looks'],
        example='looks',
    ),
    'sheet': dict(
        group='choose',
        does='a picture of the effects you name, to choose by eye',
        tool='fx/sheet.mjs',
        example='sheet - effects.jpg tight-type,glass-pill',
    ),
    'beats': dict(
        group='choose',
        does='tempo and beat times of a piece of music',
        tool='sound/beats.py',
        example='beats bed.mp3',
    ),
    'sounds': dict(
        group='choose',
        does='write the sound effects, or music made here, as .wav files',
        tool='sound/export.py',
        example='sounds',
    ),
    'skill': dict(
        group='other',
        does='YouTube video or transcript to a skill an AI can use',
        tool='yt-to-skill/yt2skill.py',
        example='skill draft tutorial.srt',
    ),
    'audit': dict(
        group='other',
        does='do AI assistants recommend this business?',
        tool='ai-visibility/audit.py',
        example='audit new "Shop" --type cafe --city Pune',
    ),
    'site': dict(
        group='other',
        does='website for a local business',
        tool='site-kit/site.py',
        example='site build business.json',
    ),
    'sitecheck': dict(
        group='other',
        does='can AI assistants read this website?',
        tool='site-kit/check.py',
        example='sitecheck https://example.com',
    ),
    'toolbox': dict(
        group='other',
        does='list or download 39 open tools by other people',
        tool='toolbox/get.py',
        example='toolbox humanizer',
    ),
    'setup': dict(
        group='machine',
        does='install what the tools need; --film adds Blender for the look film-paper',
        example='setup',
    ),
    'check': dict(group='machine', does='what is installed and what is missing', example='check'),
    'selftest': dict(
        group='machine',
        does='try every part on this computer and write a report',
        tool='core/selftest.py',
        example='selftest',
    ),
    'speed': dict(
        group='machine',
        does='find the fastest way to draw here, and remember it',
        tool='core/speed.py',
        example='speed',
    ),
}
