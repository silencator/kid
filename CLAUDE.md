# "Kid" channel: house rules for every episode

A 3D cartoon series about a chubby street kid who wants to be a footballer. Every episode is about a minute and ends on something that makes people wait for the next one.
Same quality and format as the owner's other channels. Keep the characters and stories of the channels apart.

## RULE NUMBER ONE (the owner's words)
"No glitches through ears and hands and stuff please. Whatever makes it AI slop looking, don't do."
- Nothing goes through anything: hands, arms, sleeves, ears, bodies, ball, rope, props. No arm snaps, no sliding, nothing pops.
- **The ball only moves when something really touches it**, and it stops on the surface it hits.
- Before sending: `bash tools/ck.sh 60` (measures every hand, arm, ear, body, foot and ball in every frame), then look at the start and end of every shot (`tools/sheet.py`) and slow motion of every hit, kick, step and jump (`tools/slow.py`). Fix, then render.
- Look at close-ups at full size too. Only that showed the split shoulders and hips, the skin through the shirt and the lace inside the boot in episode 1.

## How we make them
- **Never Blender. Do not spend credits** (no paid image, video or voice generation). Everything is code: three.js, one picture per frame, like the Smart repository.
- Script + voice file = make the finished video and send it. Do not ask again about style. Say the finish time in Swiss time. Speak simple English to the owner.
- **A lot of shots** (owner): about one every 1.2 s (71 in 84 s in episode 1). Change size all the time: wide, face, hand or foot, from above, behind the ball. The camera never stands still.
- **It must feel like one film** (owner): plain cuts, no transition effects. The action goes on over the cut (a run in one shot is the kick in the next, never a restart), and the street sound runs on under the cuts.
- **Loop:** the last shot flies back into the exact first picture.
- First picture = the whole crazy moment. Sound from second 0. Scripts start with "He".
- Captions: Montserrat 800, lower case, white with a soft shadow, one yellow word, always low on the screen. No other text.
- Voice faster with `tools/voice.py`. Quiet Epidemic Sound music about 20 dB under the voice, silent just before the big moment. A sound for every action you see.
- 1080x1920, 60 fps, 20 Mbps, -14 LUFS.

## Characters (`goalpost/cast.js`, sculpted in `goalpost/py/models.py`)
- **The kid, FINAL, never change him:** round head, messy black hair, thick brows, big brown eyes, round nose, big ears, chubby cheeks and belly, a gap in his teeth (always the same place), teal shirt too short for his belly with 12 made of white tape, grey shorts, worn dark shoes, a hole at the toe. He says almost nothing.
- **Everyone else is fitter than him** (owner). Street boys: captain (blond, orange), goalkeeper (curly, green, gloves), glasses (red and white stripes), the small one (yellow, blue sash). Big boys: dark red and black.
- He gets older over the series but stays a bit heavy: fat but crazy good.

## Series
Five seasons, ages 8, 12, 15, 18, 22, about 20 episodes each. (Suggested to the owner, not decided yet: shorter seasons, 10 + 12 + 12 + 12 + 14 = about 60, Nino turns 12 after episode 10.) The thread: an old leather boot with his own name inside, older than his grandma.
1. The Goalpost (`goalpost/`). 2. "He's wearing a dead man's shoe." (`shoe/`, finished: 75 s, 84 shots) 3. "He just sold the only thing that made him special." 4. "He has ten minutes to become somebody else." 5. "He was finally picked first. That was the trap."
**His name is Nino** (confirmed by the owner). It is on the tag inside the boot, drawn in `street.js`.
**Nino wins with his eyes:** in every episode he notices a small thing nobody else sees (the foot in 1, the worn shoe in 2).
**What episode 1 taught us on TikTok** (27.7K views in about a day): 32% watched all 84 s, average 31 s, so most of the others left in the first 6 seconds or so. Therefore: action by second 5, never a long recap, flashbacks of about one second spread through the story, and the end must make people ask what happens next.
**Every video is longer than 1 minute** (owner, for TikTok), voice sped up as usual. Voice: ElevenLabs "Brady J - Banking Support Specialist", stability 50, similarity 75, v4.
Episode 1 is finished and the owner loved it ("insane"): it is the standard, match it or beat it.

**Move fast, out of the street** (owner, after episode 2): soon Nino plays on real green pitches, with dribbling and real match action. Do not get stuck in the small street with free kicks.

**Broadcast camera from episode 4 on** (owner's idea): in some moments use a high side camera like TV football that follows the play, 5 to 6 seconds, 10 at most, with Nino dribbling past people and shooting. Then back to the close, fast cuts.
**The owner wants many comments:** the end must leave a question people argue about, plus a pinned comment that asks it.

**Where the story stands after episode 4** (`clubs/`, 77 s, 64 shots, "He is eight years old, and four of the biggest clubs in the world came to watch one kid"): night match in a full stadium. Managers of Barcelona, Madrid, City and Liverpool came for the others, nobody for Nino. He takes the ball himself, beats almost everybody (two long TV shots, 7 s and 5.7 s), his trick: they all look at the ball, nobody looks at his eyes. He looks left, everybody goes left, he goes right. He walks the ball in, 1:0. The four managers run to him with four small shirts, his name is already on them. The end asks: where should Nino go? The comments decide episode 5. Never tell or write in this public repository what would happen at each club. Only club names and colours, no real logos, no real managers.

**Where the story stands after episode 3** (`match/`, 73.5 s, 88 shots, "He sold his magic shoe this morning"): Nino sold the right boot for the rent to the hooded boy, who already had the left one. First match on real grass, Nino barefoot, 2:1. He noticed that the boots are too big and cannot stop, so he stops the ball and the boy flies out of them. The man with the notebook wrote down ONE name, never shown. The hooded boy has no name yet: dark fringe, grey-blue eyes, his hood is down now. The boots are his grandpa's, flat cap and moustache, alive at the fence. The old man of episode 2 goes white: that is his brother, the one they buried. Open questions: whose name, who is in the grave, and who owns the boots now.

**Where the story stands after episode 2:** Nino has the right boot (too big, three socks, worn on the OUTSIDE). It belonged to the old man's brother, also called Nino, who was buried in the other one. Last picture: a stranger in a black hood in the alley, no face, wears the left boot, foot on a ball. He also stands far behind Nino in the first picture. The captain was the goalpost this time, the old man's window is broken. The last two script lines were recorded later and joined to the voice.

## New look from episode 5 on: INK STYLE (`ink/`, the owner loves it: "10 times more")
- Looks 2D: flat bright colours, thin black ink lines, one hard shadow, calm poster-like shots. It is 3D underneath, all in code. Episodes 1 to 4 keep the old look.
- **New Nino** (replaces "never change him" from episode 5 on): still 8, but fit, cold and nonchalant, sleepy eyes, new fresh haircut, a cool kid. The owner makes the character sheet: wait for it. Suggested details, not confirmed yet: two taped fingers on the left hand with a teal line, a cut in the left eyebrow, one new white boot and one old worn boot.
- Story idea for episode 5 (owner): he picked his team, sees how the other players look and gets his own new style.
- `ink/engine.js` = lines, shadow, glow, `Loft` skins, `mesh` from an sdf. `people.js` = `man({colours, hair, n})` with `.pose({root, yaw, lean, feet, arms, head})`. `world.js` = pitch by the sea, goal, net, ball, bird. `film.js` = the 10 s test. `bash sheet.sh out/s.jpg 1,2,3` pictures, `bash render.sh` film (720p, 75 s for 300 frames), `?style=big` = 1080x1920 (`--style=big`).
- **Captions in ink style: Dela Gothic One** (owner picked it, npm `@fontsource/dela-gothic-one`), lower case, white `#fffdf2` with a thick ink line `#0d1a22`, one yellow word `#ffd21f`.
- **Format from episode 5 on: 4:3, 1440x1080** (owner), captions small (about 4.6% of the height), **camera angles like in a film** (low on the grass, hands, eyes, over the shoulder of a defender, through the net).
- New Nino is built: `nino.js`, `nino()` with `.pose({root, yaw, feet, arms, head, look, smile 0-1, open, blink, brow})`, `look.js` shows him from all sides (`--move=look`). `film2.js` = 10 s test the owner asked for. `bash render2.sh film2 1440x1080` renders it in 4 parts (about 2 minutes), `python3 mix2.py` the sound.
- Episode 5 story (script agreed in the chat, the club name comes from the votes): he signs as the old Nino in the old look, they laugh, he walks through the gym door and the world becomes ink style, three months of training, he is the fastest, one white and one red boot, a shirt without a number: 7, 10 or 12? We do not show which one he takes.
- **Nino's celebration** (owner picked it): both pointing fingers in his ears, eyes closed, cold face (`arms: [{to, pole, hq, one: 1}]` for both hands, `blink` above 1 = really closed eyes, see `poster.js`, the 9:16 story picture: `--move=poster --style=1080x1920 --stills=0.1`). He likes it with blue sky, palm trees, the goal and the pitch in the picture, Nino big, not too much light, no people. `two: 1` = the salute with two fingers, not used now.
- **POV shots** (owner's idea, for the future: ONLY when he says "let's do POV", not in episode 5): we see through Nino's own eyes, 2 to 4 seconds: he puts his boots on, walks through the tunnel, looks left and right, the crowd says his name, he sees himself on a small TV. Short, for the big moments, with his breathing in the sound.
- **"Top 10 goals of Nino"** (owner's idea, for the future, ONLY when he says so): a goal compilation like real football edits, with a funk song and cuts on the beat, no story voice. Every goal has its own camera: free kick seen from the referee's eyes, knuckleball from behind the ball, TV camera, through the net. When he scores, the beat drops and the picture turns black and white (owner's idea), cold and nonchalant. Knuckleball in the style of Cristiano Ronaldo's free kicks.
- Plan: about 60 videos, ages 8 (10), 12 (12), 15 (12), 18 (12), 22 (14). He wins everything at 22, then a new series starts.
- Check next time: the shadow on the red boot changes a little while he stands.
- The owner's character sheet of the new Nino is here: short black buzz cut with a fade, teal shirt 12, long teal sleeve and two taped fingers on the left arm, white band on the right wrist, RED boot and high sock on the right foot, WHITE boot and low sock on the left foot. The side view of the sheet has the boots swapped, the front view is right.
- To improve: round shoulders in close-ups, knees of the waiting goalkeeper, a faster run, more life in the background.

## Messi series (`leo/`, second series of this channel)
Little Leo's life in 6 episodes, he is older in each one, and each must make sense alone. 1. Put him in (4 years old, `leo/`). 2. He stopped growing, the medicine. 3. The contract on a napkin. 4. First match for Barcelona. 5. The lost finals. 6. World Cup, he points at the sky for grandma.
- Same rules, look, captions and number of shots as Nino (owner). Never mix the characters of the two series.
- Everybody is in `leo/cast.js`: leo (long red and white shirt), leoc (his own clothes), leo10, gran, coach, oldc (the coach, old), team ma mb mc, other team ra rb rc big, doc. Places in `leo/pitch.js`: pitch, room, wall with the growing shadow, doctor.
- `walk()` walks anybody on a curved line with feet that do not slide, `dribble()` moves the ball only when his LEFT foot touches it. `tools/big.sh out.jpg t1 t2` full-size looks, `bash tools/ck.sh 60 [from to]` glitch check.
- Do not say his name in the title: the name is the surprise at the end.

## Work
- Faces never switch in one frame: use `win()` / `E()` in `film.js`, never `u < x ? 'a' : 'b'`. After joining, run `tools/jumps.py` and look at every hit that is not a fast ball or foot.
- Small fix after the render: `bash tools/patch.sh "9.267 10.6"` (seconds), then `python3 tools/assemble.py`.
- New in `shoe/` (copy this folder for Nino episode 3, it has everything of `goalpost/` too): `P('nino').wear('boot'|'sock'|'old')`, old man `old`, hooded stranger `str`, big goalkeeper `gk`, the brothers `br1 br2`; `S.glass(seconds)` breaks the window; `kick(..., {cal})` moves the kicker so the shoe touches the ball exactly; `cpost()` captain as goalpost.
- `node tools/touch.mjs from to` how far every shoe is from the ball (must come to about 0 at the kick, never clearly below). `node tools/boot.mjs from to` the same for the flying boot and the people. `node tools/look.mjs out.jpg file.js` quick test pictures.
- Cameras: 9:16 is narrow. Three people side by side need about 3.5 m distance at fov 46. Look at every shot on a sheet before the fine checks.
- New in `match/` (copy THIS folder for Nino episode 4, it has everything of `shoe/` too): `green.js` = the real pitch (goals at z 0 and 22, side lines x -6 and 6, fence x -7.6, `S.net`, `S.score2(a,b)`, grass blades that follow the camera with `S.grassAt`), Nino's door at night, money, notebook `S.page`. `cast.js`: `P('nino').wear('bare')`, hooded boy `str` with `hood(1|0)` and `wear('one'|'both'|'socks')`, `gpa` grandpa, `sct` man with the notebook, `fa fb fc fd` people at the fence. `film.js`: `walk dribble sole runBrake skid sit crowd scout ready`.
- New in `clubs/` (copy THIS folder for Nino episode 5, it has everything of `match/` except the village): the shots are in `film_body.js`, the helpers in `film_head.js`, `bash b.sh` joins them into `film.js` (never edit `film.js` itself). `green.js` = night stadium (goals at z 0 and 44, side lines x -13 and 13, bench of the managers at x -14.5, screen `S.score2`, crowd `S.U.uJ` 0 calm to 1 wild, `S.flash` camera lights, `shirts`, `cup`, `spill`). `cast.js`: managers `m1 m2 m3 m4` (Barcelona, Madrid, City, Liverpool), other team `o1 o2 o3 boss buzz long gk`, own team `tcap tglas ttiny keep`.
- TV shot: a path with `track`, a speed with `spd`, the camera with `tvc`, and the defenders meet him at the time `zAt` gives. `tools/voice.py` has `KEEP` for long pauses in the voice. `node tools/tt.mjs` prints every touch of the ball for the sound. `tools/ckp.sh "17 18.5" "40 42"` checks only some seconds.
- Never run two `ck.sh` at the same time in one folder: they delete each other's files. Look for "parts done: N/N" at the end.
- Render time: about one hour for 74 s on the 4-core machine with the grass.
Start a new episode from a copy of `clubs/` (or `match/`). `npm install` there, then:
`python3 tools/sheet.py out/s.jpg .03,.97 1-20` pictures of shots | `python3 tools/slow.py out/s.jpg 52.2 53 .04` slow motion | `bash tools/ck.sh 60` glitch check | `python3 audio/mix.py && bash tools/master.sh` sound | `bash tools/render_final.sh`, `python3 tools/assemble.py`, `python3 tools/jumps.py` final file.
- `film.js` = all shots. `kid.js` = body and movement. `street.js` = places and props. `assets/models.bin` = the sculpted parts (rebuild: `python py/models.py [names]`, needs numpy, scikit-image, fast-simplification).
- Do not edit the js files while the final render runs.
- The repository is public: never commit voice, music, sound files, signed links or keys. `tools/fetch_sfx.py` gets the sounds from the session log.
