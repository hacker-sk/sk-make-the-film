"""Narration for the ancient-baby film: Gemini TTS (engine/audio.py, same keys as the rest of the repo),
fitted to the script timestamps, mixed over the music / ambience / sfx stems with ducking -> final_mix.wav"""
import importlib.util, os, subprocess, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('engine_audio', os.path.join(HERE, '..', '..', 'engine', 'audio.py'))
EA = importlib.util.module_from_spec(spec); spec.loader.exec_module(EA)

SR = 44100
TOTAL = 410.0
VOICE = os.environ.get('NARRATOR_VOICE', 'Charon')
STYLE = ('a warm, conversational documentary storyteller: curious, a little playful, cinematic and unhurried, '
         'with gentle wonder and clear English')

# (planned start second, text) -- the script's own wording, section by section
SECTIONS = [
 (0, """Imagine watching a horse give birth.

Within an hour, its baby is already trying to stand. A few hours later, it's walking around, following its mother.

Now imagine a human baby.

You bring one into this world, and it can't even hold its own head properly.

It can't walk, can't find food, can't escape danger, and can't survive without someone looking after it.

And here's the funny part. We're supposed to be the smartest animals on this planet.

So why are our babies so useless at the beginning?

Well, there's a reason.

Our brains have an enormous amount of growing left to do after birth. And unlike many animals that become independent quite quickly, we're going to need years of care before we're ready to survive on our own.

So imagine you're living 50,000 years ago.

You've just become a parent.

Congratulations!

But there's no hospital, no baby formula, no supermarket, and no comfortable little nursery waiting for you.

In fact, you've got a much bigger problem.

You still need to survive yourself."""),
 (55, """Let's say it's morning.

The camp is waking up. People are getting ready to find food.

Some of them are going hunting. Others are going to collect fruits, berries, roots, nuts, or whatever they can find.

And here's something most people get wrong about ancient humans.

They imagine men hunting huge animals every day while everyone else waits for dinner.

But hunting wasn't a guaranteed food delivery service.

Sometimes the hunters came back with an animal. Sometimes they came back with absolutely nothing.

And in many hunter-gatherer societies, gathering plant foods provided more calories than hunting.

People collected underground roots using digging sticks, picked berries, gathered fruits, and searched for honey.

In fact, some Hadza hunters in Tanzania have a rather unusual hunting partner.

It's a bird called the honeyguide.

This bird can lead hunters to wild beehives. The hunters follow it, smoke the bees out, collect the honey, and leave some of the wax behind for the bird.

Yes, humans actually have a food partnership with a bird!

Now imagine trying to do all this while raising a baby.

And this brings us to something interesting.

You didn't necessarily have to do everything alone."""),
 (120, """In some hunter-gatherer communities, babies were carried along on daily food-gathering trips.

Take the Hadza, for example.

Nursing babies could accompany their mothers while they travelled to collect food. They weren't simply left in a house while everyone went out.

And as they grew, they gradually spent more time with other people in the camp.

Think about the people around you.

Your partner, siblings, grandparents, other relatives, and friends.

Someone might hold your baby while you eat. Someone else might watch the little one while you collect water or prepare food.

And fathers weren't necessarily just men who went hunting and returned with meat.

They could contribute food, protect children, carry them, and take part in their upbringing.

And the people around you didn't necessarily belong to what we would recognise as a modern nuclear family.

Relationships varied. Some men had children with more than one woman, some women had children with more than one man, and some people formed long-term pairs.

But your child's world could extend far beyond just its biological parents.

And that was useful.

Because babies take years to grow up, and the next few years are going to be quite an adventure."""),
 (185, """Here's something else.

You couldn't necessarily settle in one place and expect nature to bring food to your doorstep.

When nearby food and water became scarce, your group might have to move.

In fact, some hunter-gatherer communities moved their camps every two or three months.

Take the Hadza again.

Their food supply changes with the seasons.

During the dry season, water becomes harder to find, and animals gather around the remaining water sources. This can make certain kinds of hunting easier.

When the wet season arrives, the available foods change. Honey becomes more common, while other plants and fruits become available at different times.

And the really interesting part?

Your entire daily routine could change with the weather.

Where you camp, what you eat, where you travel, and how you find food all depend on what's happening outside.

Now imagine carrying a toddler through all of this.

And you haven't even had dinner yet!"""),
 (245, """Well, hopefully the hunters were successful.

Because when they brought back a large animal, it could mean food for more than just one family.

Meat was often shared among members of the group.

And this wasn't always a small achievement.

Archaeologists have found evidence of early humans butchering animals with stone tools millions of years ago.

They've also found wooden hunting spears dating back around 400,000 years.

So humans had been developing ways to hunt, cut, prepare, and share food long before farming existed.

And what about cooking?

Well, fire changed everything.

Cooking made many foods easier to digest and helped humans get more energy from what they ate.

So imagine the evening.

The day's food is being prepared. People are eating, talking, sharing what they've found, and looking after the younger children.

And somewhere in that group, there's a baby who has absolutely no idea how much work went into getting that meal!

But the day isn't over.

Because now comes the difficult part.

It's time to sleep."""),
 (305, """As your baby gets older, it starts exploring the world.

And there are no schools, no classrooms, and no YouTube tutorials teaching it how to survive.

It learns by watching adults.

Children begin by copying simple activities. They play with other children, observe food gathering, practise using small tools, and gradually learn which things are useful and which things are dangerous.

And something particularly interesting happens.

Children don't just learn from their parents.

They learn from older children, other adults, and practically everyone around them.

Foraging skills can begin developing in early childhood, while more difficult skills like hunting and making complex tools often take years to master.

So that little baby you were carrying around?

Eventually, it becomes someone who can find food, understand its surroundings, help younger children, and contribute to the group.

But here's the question.

After spending your entire life raising children this way, what happens when humans stop constantly moving around?"""),
 (355, """Eventually, in different parts of the world, humans began farming and settling in permanent communities.

Food could be grown, stored, and managed differently.

Land, animals, houses, and stored wealth became increasingly important.

And that also changed relationships, marriage, inheritance, and the way families were organised.

But here's something I find particularly interesting.

Even after all those changes, one thing remained the same.

Human babies still needed years of care.

Today, we have hospitals, comfortable homes, baby food, medicines, and almost everything our ancestors could only dream about.

But raising a child is still a massive responsibility.

And maybe that's because humans were never meant to raise children in isolation.

Our ancestors didn't survive because their babies were stronger.

They survived because adults protected them, fed them, carried them, taught them, and helped each other raise the next generation.

So maybe the most important thing humans ever invented wasn't a spear, a house, or even a fire.

It was the idea of taking care of one another."""),
]
MAX_SPEEDUP = 1.28


def read_stem(path):
    with wave.open(path, 'rb') as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').reshape(-1, w.getnchannels())[:, 0]
    return x.astype(np.float32) / 32768.0


def speed_up(x48, ratio):
    if ratio <= 1.01:
        return x48
    EA.write_wav('_in.wav', x48)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', '_in.wav', '-filter:a', 'atempo=%.4f' % ratio, '-ac', '1', '-ar', str(EA.SR), '_out.wav'], check=True)
    with wave.open('_out.wav', 'rb') as w:
        y = np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').reshape(-1, w.getnchannels())[:, 0]
    return y.astype(np.float32) / 32768.0


def main():
    N = int(TOTAL * SR)
    voice = np.zeros(N, np.float32)
    cursor = 0.0
    for i, (start, text) in enumerate(SECTIONS):
        x = EA.tts(text, voice=VOICE, style=STYLE)
        if x is None:
            print('ERROR: narration could not be generated (check the GEMINI_API_KEY secrets)', file=sys.stderr)
            sys.exit(1)
        end_plan = SECTIONS[i + 1][0] if i + 1 < len(SECTIONS) else TOTAL - 1.0
        window = end_plan - start - 0.8
        dur = len(x) / EA.SR
        ratio = min(MAX_SPEEDUP, dur / window) if dur > window else 1.0
        x = speed_up(x, ratio)
        dur = len(x) / EA.SR
        at = max(float(start), cursor + 0.5)
        print('section %d: %.1fs speech (x%.2f), placed at %.1fs -> %.1fs' % (i + 1, dur, ratio, at, at + dur), flush=True)
        y = EA.resample(x, EA.SR, SR)
        a = int(at * SR); b = min(N, a + len(y))
        voice[a:b] += y[:b - a]
        cursor = at + dur
    if cursor > TOTAL - 0.5:
        print('WARNING: narration ends at %.1fs, the film is %.0fs; the tail will be faded' % (cursor, TOTAL), file=sys.stderr)
    music = read_stem('stem_music.wav')[:N]; amb = read_stem('stem_ambience.wav')[:N]; sfx = read_stem('stem_sfx.wav')[:N]
    n = min(len(music), len(amb), len(sfx), N)
    bed = 0.26 * music[:n] + 0.16 * amb[:n] + 0.42 * sfx[:n]
    env = EA.movavg(np.abs(voice), int(0.15 * SR))[:n]
    duck = 1 - 0.55 * np.clip(env * 8, 0, 1)
    mix = voice[:n] * 1.0 + bed * duck
    fade = int(1.5 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
    peak = float(np.max(np.abs(mix)))
    if peak > 0.89:
        mix *= 0.89 / peak
    y = (np.clip(mix, -1, 1) * 32767).astype('<i2')
    with wave.open('final_mix.wav', 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.repeat(y[:, None], 2, axis=1).tobytes())
    print('final_mix.wav written')


if __name__ == '__main__':
    main()
