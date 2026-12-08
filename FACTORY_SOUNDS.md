# Orba 1 factory sound catalogue

The 216 factory sounds that work on an Orba 1 (out of 242) from Artiphon's factory preset library, generated 2026-12-08 by `tools/make_catalog.py`.

| Category | Sounds listed | Left out (need recorded samples) |
|---|---|---|
| Lead | 70 | 0 |
| Chords | 70 | 0 |
| Bass | 54 | 0 |
| Drums | 22 | 26 |

26 drum kits are left out: they mute most of their synth drums and use recorded sample drums instead, which an Orba 1 cannot play, so they'd be sparse or nearly silent. Run `make_catalog.py --all` to list everything.

## How to load a sound

Pick a part (Lead, Chords, Bass or Drums) and a sound name, then run this from the project folder:

```
python "tools/load_preset.py" Lead "Hand Pan"
python "tools/load_preset.py" Drums "1981"
```

The sound changes immediately. **To keep it, turn the Orba off with its power button and on again** (the Orba saves its current sounds when it powers off). To go back to the previous sound, run the same command with `--undo` instead of a sound name.

Any melodic sound can go into any melodic part (Lead, Chords, Bass), e.g. a Bass sound in the Lead slot. The tool uses the sound made for that part when a name exists in several categories (e.g. "1981").

## Key

- Orba not connected when this file was made, so current sounds are not marked.
- **synth**: made entirely by the Orba's synthesizer. Loads exactly as designed.
- **sampled**: in the Artiphon app (and on Orba 2) this sound also used recorded samples. Only its synth settings can be loaded onto an Orba 1, so it may sound simpler or different than you remember. (Hand Pan is one of these and sounded right when tested.)
- **partial**: an older sound with 3 settings (pan by note, pan randomize, filter resonance key) that have no known place on the Orba 1; everything else loads.
- Drum kits: **full synth kit** = all 9 synth voices (5 drums, 3 cymbals, shaker) play on Orba 1.
- Tags are Artiphon's own (#fun, #real, ...).

## Lead (70)

- **1981** — Control the tone with Radiate, and tap softer or harder to change the character.  
  _synth · #classic_
- **All Out** — A driving lead with an intense vibrato.  
  _synth · #experimental_
- **Ambeeant** — A long and beautiful bell-like tone.  
  _synth · #ambient #dark #different #relaxing #meditation_
- **Ambient Aether** — In Ancient Philosophy and Mysticism, "Aether" was believed to be the fifth element (after earth, air, fire, and water) that filled the universe beyond terrestrial space. It was thought to be the pure, heavenly substance that made up the stars and celestial realms.  
  _synth, partial · #synth #ambient #pads_
- **Back and Forth** — Want to bow a synth? Try this preset.  
  _synth · #experimental #different #bowed #synthesized_
- **Back Roads** — Bring this preset to your next hoedown!  
  _sampled, partial · #country_
- **Bedroom** — Welcome to the island of the future. Tilt to add chorus and filter effects, and you'll discover a steel drum from an alien planet.  
  _synth · #fun #different · by Justin Sullivan_
- **Boomy Booms** — A triumphant trumpet-like sound for a totally tenacious topline.  
  _synth · #hiphop #dark #guitar · by Richard Devine_
- **Bossa Horns** — Bright horns to complete your bossa nova beat.  
  _sampled · #acoustic #brass_
- **Bright Violin** — A bright violin with beautiful vibrato.  
  _sampled · #acoustic #real #strings_
- **Cartridge** — Sometimes all you need is a square wave. But unlike chiptune songs of the yesteryear, this preset lets you pitch bend. Move your finger side to side on a pad to bend notes up and down.  
  _synth · #videogame #fun_
- **Chill** — Every chill evening needs a trombone solo. Slide from pad-to-pad for a glissando effect.  
  _synth · #vibey_
- **Chorda Lead** — Did you know the word "violin" takes origin from Vitula, the Roman goddess of joy?  
  _sampled, partial · #violin #strings #real_
- **Clavi Wonder** — Clav-tastic!  
  _sampled · #real #fun_
- **Clean Guitar** — A smooth electric guitar.  
  _sampled · #vintage #hiphop #electronic #guitar_
- **Comet** — Constellations.  
  _sampled · #synth #electronic #vintage_
- **Console** — Dirty old school strings.  
  _sampled · #8bit #electronic #strings_
- **Crispy Pluck** — A small, sharp, plucky synth stab.  
  _synth · #basic #pluck #bright_
- **Cyberpunk** — Step into the future through the nostalgic glow of the past with a collection of sounds inspired by Synthwave. This sound is your key to a retro-futuristic soundscape, blending the lush analog vibes of 80s synth bass with the shimmering digital edge of tomorrow.  
  _sampled, partial · #synthwave_
- **Dark Horn** — A dark solo horn for your playing-pleasure.  
  _sampled · #real #brass #acoustic_
- **Daydream** — Plucky something-or-other.  
  _sampled · #relaxing #spacey #pluck_
- **Electro** — Oh-so-prominent 2020s vocal chops for dance-pop drops or chill electropop vibes.  
  _sampled · #electronic #fun #real_
- **Epic** — Quick strings for a quick musical break.  
  _sampled · #different #strings_
- **Eyes Closed** — Something sweet, something salty. Play these dulcet tones and then add some grit with Tilt.  
  _synth · #ambient #challenging_
- **Fairytale** — Enter a world full of enchanted forests and mystical creatures with this whimstical synth.  
  _synth, partial · #synth_
- **Faux** — A smooth lead for smooth melodies.  
  _synth · #organic_
- **Floating** — An acoustic and natural-sounding solo violin.  
  _sampled · #relaxing #spacey #strings #real #acoustic_
- **Flowing Fiddle** — It's a fiddle, but it bends.  
  _sampled · #strings #glide_
- **Funk Electric Guitar** — This clean electric guitar sound is sure to help you find your groove.  
  _sampled, partial · #sample #funk #guitar_
- **Funky** — Driven guitar tones!  
  _sampled · #guitar #different #fun #real_
- **GeoShred Diatonic Tilt** — This preset is designed to work with GeoShred.  
  _synth · #tilt #pitch #geoshred · by GeoShred_
- **Glass Clink** — Attention, attention! I'd like to give a toast... to music and creativity!  
  _sampled, partial · #sample #foundsounds #real #foley_
- **Glockenspiel** — A real-life Glockenspiel!  
  _sampled · #real #fun_
- **Grand Piano** — On-the-go grand.  
  _sampled · #acoustic #real #keys #piano_
- **Grapefruit** — Light, airy, and oh-so responsive. No tropical house song is complete without a flute to play your topline.  
  _synth · #tropicalhouse #fun · by Richard Devine_
- **Halo** — Halos are fun because they float. This sound bends and buzzes so it can fly around your head.  
  _sampled, partial · #bend #buzz_
- **Hand Pan** — With a mysteriously hypnotic tone and beautiful scales, the hand pan draws its origins from the steel drum family, echoing the steel pans of the Caribbean Islands.  
  _sampled · #zen #real_
- **Island Brass** — Bright dub-style brass.  
  _sampled · #world #brass #fun #acoustic_
- **Jackhammer** — Ominous plucks recorded in a big room.  
  _sampled · #hard #underground #pluck #dark_
- **Jam** — Clean and bright electric piano.  
  _sampled · #real #fun #keys_
- **Jive Vibes** — It's literally a vibraphone.  
  _sampled · #acoustic #real_
- **Koto** — A plucky and percussive Japanese instrument.  
  _sampled · #acoustic #world #real_
- **Lifelike** — This sound started with a few oscillators and grew into a carefully crafted imitation pipe organ!  
  _synth · #synthesized #organ_
- **Lofi Plucks** — The sound of a plucked instrument with fuzzy textures.  
  _sampled · #hiphop #electronic #pluck_
- **Lonely Synth** — Let this preset keep you company when it feels like you're all alone out there.  
  _sampled, partial · #solemn #lonely #melancholy_
- **Marimba** — A bright and playful percussive lead!  
  _sampled · #real #fun #acoustic_
- **Micronoise** — Noise can be tuned when your ears become microscopes. Through compressing and shaping electric frequencies, this sound will help your ears dance, and just maybe change the way you listen to the noises all around you.  
  _synth · #pluck #short #synth_
- **Millenium** — A synth lead to celebrate the future.  
  _sampled · #synth #electronic #fun_
- **Minimax** — A bit like a wobbly vibraphone, this is the perfect lead to complete your minimal electro track.  
  _synth · #electro #minimal #fun · by Richard Devine_
- **Noir** — Motown vibes.  
  _sampled · #strings #acoustic #real_
- **Ohm** — Little digital raindrops that compliment darker, slower sounds.  
  _synth · #soft #relaxing #meditation #wellness_
- **Orba** — A friendly pluck that changes to a bowed "mello" tone the moment you Tilt. Lay flat and an octave up (A + Pad 8) for punchy harp notes, or Tilt and play one octave down to add a cello-like mood.  
  _synth · #basic_
- **Orba 2 Lead** — A beautiful and simple solo piano. That is, until you tilt.  
  _sampled · #acoustic #real #keys #piano_
- **Party Guitar** — An electro-acoustic guitar.  
  _sampled · #acoustic #real #fun #guitar_
- **Pieces** — It's giving "ominous soundtrack that plays right before the villain makes their dramatic unexpected entrance" vibes.  
  _synth · #dark #fun #ominous_
- **Pineapple** — Think sitting on the beach drinking a cocktail out of a coconut.  
  _sampled · #electronic #fun #pluck_
- **Revolve** — Vocal ooooooo (but distorted).  
  _sampled · #underground #real_
- **Shakuhachi** — A Shakuhachi is a Japanese flute.  
  _sampled · #relaxing #acoustic #world_
- **Skyscraper** — Motown, but grittier. Think... Mo-CITY  
  _sampled · #hiphop #strings_
- **Slide Wah Guitar** — A sliding guitar with a wah pedal effect.  
  _sampled, partial · #sample #guitar #wah #slide #funk_
- **Slinky** — This sound was carefully crafted to embody the fluid, dynamic movement of a slinky in motion; bouncy, stretchy, and springy!  
  _synth, partial · #synth_
- **Smoove** — Sparkling keys that contrast the synthy sounds.  
  _sampled · #keys #real #synth_
- **Soda Pop** — This synth is sure to help you make a beat as fresh as a cold can of cola on a hot summer day!  
  _synth, partial · #synth #bright #pop_
- **Staccato Saxophone** — Sax solo anyone?  
  _sampled, partial · #country_
- **Sunrise** — Happy and hopeful synth strings to pull you forward.  
  _sampled · #hiphop #electronic #strings_
- **The ATL** — Your must-have synth lead.  
  _sampled · #hiphop #synth #electronic_
- **Tilt Lead** — With this preset, Tilt will raise a note's pitch by two semitones.  
  _synth · #tilt #pitch #ambient_
- **Toybox** — Who let the toddlers get their hands on the Artiphon sounds again?  
  _sampled · #fun #unique #glide_
- **Wavy** — Mind-bending, oscillating guitar tones.  
  _sampled · #guitar #real #fun_
- **Zen** — Save this one for a rainy day.  
  _sampled · #spacey #relaxing #guitar_

## Chords (70)

- **1981** — A sparkly set of synth chords.  
  _synth · #classic_
- **All Out** — A bright string section with plenty of reverb to flesh out your track.  
  _synth · #experimental_
- **Ambeeant** — A soft and somber set of chords with just a pinch of brightness to add some definition to your composition.  
  _synth · #ambient #dark #different #relaxing #meditation_
- **Ambient Aether** — In Ancient Philosophy and Mysticism, "Aether" was believed to be the fifth element (after earth, air, fire, and water) that filled the universe beyond terrestrial space. It was thought to be the pure, heavenly substance that made up the stars and celestial realms.  
  _synth, partial · #synth #ambient #pad_
- **Angelic Piano** — Polyphonic glide anyone?? These otherworldly keys are guaranteed to take you swooping, soaring, and sailing through the clouds.  
  _sampled · #spacey #keys #glide_
- **Back and Forth** — These chords might make you feel a little unstable. Expect the unexpected.  
  _synth, partial · #experimental #different_
- **Back Roads** — Bring this preset to your next hoedown!  
  _sampled, partial · #country_
- **Bedroom** — These short and sweet chimes create a music box effect.  
  _synth · #fun #different · by Justin Sullivan_
- **Big Strings** — A big string ensemble.  
  _sampled · #acoustic #real #strings_
- **Boomy Booms** — These clangy chords are designed to stand out. Radiate to adjust level in real time. You'll find that you can affect volume this way on many Chord presets.  
  _synth · #hiphop #dark #guitar · by Richard Devine_
- **Bossa Guitar** — A clean, jazzy guitar.  
  _sampled · #acoustic #guitar_
- **Bright Horns** — A bright brass section.  
  _sampled · #relaxing #acoustic #real #brass_
- **Cartridge** — Bright and light. These chords sound like that day you stayed home sick to save a princess trapped in a castle. To make this sound even more vintage, try Tilting as you play.  
  _synth · #videogame #fun_
- **Chill** — Chords that set the mood with just a little bite. Color and chorus intensify as you Tilt.  
  _synth · #vibey_
- **Chorda Chords** — Take the stage with this SHRED-TASTIC electric guitar.  
  _sampled, partial · #guitar #shred #real_
- **Citrus** — Bright, bright, bright grand piano.  
  _sampled · #electronic #fun #keys #piano_
- **Clavi Wonder** — Clav-tastic!  
  _sampled · #real #fun_
- **Console** — An old school piano.  
  _sampled · #8bit #piano #keys #electronic_
- **Cyberpunk** — Step into the future through the nostalgic glow of the past with a collection of sounds inspired by Synthwave. This sound is your key to a retro-futuristic soundscape, blending the lush analog vibes of 80s synth bass with the shimmering digital edge of tomorrow.  
  _sampled, partial · #synthwave_
- **Daydream** — Use Tilt to make this preset sing.  
  _sampled · #relaxing #spacey_
- **Dusty Horns** — A vintage-sounding horn section.  
  _sampled · #vintage #hiphop #electronic #brass_
- **Electro** — Blooming, spacey synth.  
  _sampled · #electronic #spacey #synth_
- **Epic** — Percussive chimes.  
  _sampled · #organ #keys #different_
- **Eyes Closed** — This sound is inspired by Spector-esque strings. You'll notice a quick attack mixed with the throatiness of a clavichord.  
  _synth · #ambient #challenging_
- **Fairytale** — Enter a world full of enchanted forests and mystical creatures with this whimstical synth.  
  _synth, partial · #synth_
- **Faux** — This Chord preset has a mallet-like tone when Tapped and a more prolonged tremolo effect when Tilted.  
  _synth · #organic_
- **Floating** — Dark but beautiful horns with a Mellotron-like quality.  
  _sampled · #spacey #relaxing #dark #brass #real_
- **Funky** — Crazy chords!  
  _sampled · #guitar #different #fun_
- **Grand Piano** — On-the-go grand.  
  _sampled · #basic_
- **Grapefruit** — These mellow chords come in with a slow attack. Add more intensity and speed up the attack with Tilt.  
  _synth · #tropicalhouse #fun · by Richard Devine_
- **Halo** — Halos are fun because they float. This sound bends and buzzes so it can fly around your head.  
  _sampled, partial · #bend #buzz_
- **Hammond Organ** — First manufactured in 1935, the Hammond electric organ is known for its distinctive sound, which is produced by tonewheels and amplified through a speaker.  
  _sampled, partial · #sample #organ #afrobeat #jazz #funk_
- **Harpsi-pad** — This sound plucks like a harpsichord when you play sharp, quick notes. Hold that note a bit longer to you'll hear it develop into a longer-lasting synth pad.  
  _synth · #pluck #pad #evolving_
- **Jackhammer** — A spacey and wavering piano.  
  _sampled · #hard #underground #piano #lofi #keys_
- **Jam** — A great-sounding rock organ.  
  _sampled · #real #fun #keys #organ_
- **Jive Organ** — A smooth and funky jazz organ.  
  _sampled · #real #fun #keys #organ_
- **Lifelike** — Hear me out: what if reed flutes were polyphonic?  
  _synth · #reed #flute #synthesized_
- **Lofi Piano** — A piano recorded via cassette tape that was warped, processed, and otherwise gesture-ized.  
  _sampled · #hiphop #electronic #keys #piano_
- **Lonely Synth** — Let this preset keep you company when you feel like you're all alone out there.  
  _sampled, partial · #solemn #lonely #melancholy_
- **Marimba** — Bright and playful percussive chords!  
  _sampled · #real #fun #acoustic_
- **Micronoise** — Noise can be tuned when your ears become microscopes. Through compressing and shaping electric frequencies, this sound will help your ears dance, and just maybe change the way you listen to the noises all around you.  
  _sampled · #synth #electronic_
- **Millenium** — Textured strings that sound like they're from the future.  
  _sampled · #strings #electronic #fun_
- **Minimax** — This set of chords is rich with harmonic overtones.  
  _synth · #electro #minimal #fun · by Richard Devine_
- **Muted Electric Guitar** — PLUCK AWAY!!  
  _sampled, partial · #sample #funk #guitar #pluck_
- **Noir** — Piano meant for a room full of smoke.  
  _sampled · #acoustic #real #keys #piano_
- **Ohm** — Gong-like chords that work well in every octave.  
  _synth · #soft #relaxing #meditation #wellness_
- **Open** — This is a variant of the Chord preset tuning with alternate open-sounding voicings that work well in a wider variety of songs and moods.  
  _synth · #basic_
- **Orba** — A bright, playful mix between electric piano and classic organ sounds. You can sustain the note as long as you like by keeping your finger pressed down. With this Preset (and many other Chord presets), try Radiating to control the volume of the sound!  
  _synth · #basic_
- **Orba 2 Chord** — A string section you can take to the park!  
  _sampled · #acoustic #real #strings_
- **Party Berimbau** — A berimbau is a single-string percussion instrument originally from Africa. Although Berimbau is a monophonic instrument, with Artiphon's version, you can play chords!  
  _sampled · #acoustic #real #fun_
- **Passage Chords** — A set of chords inpsired by vintage pop progressions featuring a soft, breathy synth tone.  
  _synth · #pop #songwriter_
- **Pieces** — Cool as an ice pop and sweet as a lollipop, these classic synth pop chords are a go to when you need a little... pop...  
  _synth · #chill #fun_
- **Pipes** — Airy pipes to instantly set the mood.  
  _sampled · #acoustic #world #real_
- **Revolve** — Tight metallic pluck.  
  _sampled · #underground #electronic #pluck_
- **Skyscraper** — These strong, airy vocals will make you feel like you're sampling them from an old RnB record.  
  _sampled · #real #hiphop_
- **Slinky** — This sound was carefully crafted to embody the fluid, dynamic movement of a slinky in motion; bouncy, stretchy, and springy!  
  _synth, partial · #glide #bright #synth_
- **Smiley** — A suitcase (small and funky) electric piano.  
  _sampled · #real #fun #keys_
- **Smoove** — Synth sounds that feel like a Rhodes from the future.  
  _sampled · #real #keys_
- **Soda Pop** — This synth is sure to help you make a beat as fresh as a cold can of cola on a hot summer day!  
  _synth, partial · #synth #bright #pop_
- **Somber Choir** — A dark and lush choir of voices.  
  _sampled · #real #dark #acoustic_
- **Soul Chords** — Different chord voicings that include a lot of 7ths, 9ths, and 11ths – giving this organlike sound a soulful feel.  
  _synth · #gospel #soul #hiphop_
- **Steel Drums** — Caribbean style steel drums.  
  _sampled · #world #acoustic #real_
- **Sunrise** — Soft yet distinct synth chords that sound good with a cup of coffee.  
  _sampled · #synth #electronic #hiphop_
- **Synthwave** — Riding a comet named Juno.  
  _sampled · #synth #electronic #vintage_
- **The ATL** — Addictive synth chords.  
  _sampled · #hiphop #electronic #synth_
- **Toybox** — Who let the toddlers get their hands on the Artiphon sounds again?  
  _synth, partial · #fun #unique #glide_
- **Vocal Chords** — Chords from the cords.  
  _sampled, partial · #vocals #sample #singing #real_
- **Wah Guitar** — Can't get your hands on a wah pedal? We've got you covered.  
  _sampled, partial · #sample #guitar #wah #funk_
- **Wavy** — Sounds like California.  
  _sampled · #guitar #real #fun_
- **Zen** — Chimey and medatative chords.  
  _sampled · #spacey #relaxing_

## Bass (54)

- **1981** — A classic synth bass with a bouncy low end.  
  _synth · #classic_
- **80s** — That classic 80s synth bass sound.  
  _sampled · #vintage #electronic_
- **All Out** — Don't be afraid to get gritty with this percussive and hard-hitting bass.  
  _synth · #experimental_
- **Ambeeant** — A warm bass tone that comes in soft and leaves slow–like the ebb and flow of the sea.  
  _synth · #ambient #dark #different #relaxing #meditation_
- **Ambient Aether** — In Ancient Philosophy and Mysticism, "Aether" was believed to be the fifth element (after earth, air, fire, and water) that filled the universe beyond terrestrial space. It was thought to be the pure, heavenly substance that made up the stars and celestial realms.  
  _synth, partial · #synth #ambient #pad_
- **Amplified Electric Bass** — Plug it in and crank the gain! Use Tilt to activate your distortion pedal.  
  _sampled, partial · #classic_
- **Back and Forth** — Everyone loves that classic analog sound, but this preset embraces the digital-ness of it all.  
  _synth · #experimental #digital #different_
- **Back Roads** — Bring this preset to your next hoedown!  
  _sampled, partial · #country_
- **Banana** — Super buzzy (and bright).  
  _sampled · #electronic #fun_
- **Bedroom** — A bass that can be short and thumby or longer and thicker depending on your finger's position on the pad.  
  _synth · #fun #different · by Justin Sullivan_
- **Boomy Booms** — Short and pudgy, this bass is designed to complement the longer Chord and Lead sounds in "Boomy Booms." With Tilt, release time will expand, giving you a longer sound and adding a cool digital distortion.  
  _synth · #hiphop #dark #guitar · by Richard Devine_
- **Cartridge** — A bass crafted from a saw wave. Play around with different octaves to take this sound even further.  
  _synth · #videogame #fun_
- **Chill** — Introducing a new style: couch bass. Cushy lows, a hint of scratch, and smooth enough to play for hours.  
  _synth · #vibey_
- **Chorda Bass** — The average upright bass weighs a whopping 22 pounds. This one... doesn't...  
  _sampled · #upright #acoustic #deep_
- **Cyberpunk** — Step into the future through the nostalgic glow of the past with a collection of sounds inspired by Synthwave. This sound is your key to a retro-futuristic soundscape, blending the lush analog vibes of 80s synth bass with the shimmering digital edge of tomorrow.  
  _sampled, partial · #synthwave_
- **Daydream** — A synth bass with added grit!  
  _sampled · #relaxing #spacey #electronic_
- **Electric Bass** — A classic electric bass.  
  _sampled · #real #fun_
- **Electro** — Crisp and plucky synth bass.  
  _sampled · #electronic #pluck_
- **Epic** — What the kids are calling 'stank.'  
  _sampled · #different #electronic_
- **Eyes Closed** — A bass that makes it easy to add vibrato and get expressive from the start.  
  _synth · #ambient #challenging_
- **Fairytale** — Enter a world full of enchanted forests and mystical creatures with this whimsical bass.  
  _synth, partial · #synth_
- **Faux** — Try using Radiate to control the volume of this wind-like patch.  
  _synth · #organic_
- **Glide 808** — Glide into sub-space with this perfectly portamento-ed preset!  
  _sampled · #classic #sub #glide_
- **Grand Piano** — Let's give the left hand some love.  
  _sampled · #fun #real_
- **Grapefruit** — A syrupy bass that responds to even the lightest touch. Tilt to go from a natural sound to more digital vibes.  
  _synth · #tropicalhouse #fun · by Richard Devine_
- **Halo** — Halos are fun because they float. This sound bends and buzzes so it can fly around your head.  
  _sampled, partial · #bend #buzz_
- **Island** — A pretty chill synth bass.  
  _sampled · #real #fun #electronic_
- **Jackhammer** — A stubby, deep bass.  
  _sampled · #hard #underground #deep_
- **Lifelike** — A tuba-modeled bass preset to blow the house down (pun intended).  
  _synth · #synthesized #tuba #horns_
- **Lonely Synth** — Let this preset keep you company when it feels like you're all alone out there.  
  _synth, partial · #solemn #lonely #melancholy_
- **Low Choir** — The sound of humans singing together!  
  _sampled · #acoustic #world #real_
- **Micronoise** — Noise can be tuned when your ears become microscopes. Through compressing and shaping electric frequencies, this sound will help your ears dance, and just maybe change the way you listen to the noises all around you.  
  _sampled · #classic #e-bass #crisp_
- **Millenium** — A gritty synth bass.  
  _sampled · #electronic #fun_
- **Minimax** — A chunky bass preset full of rich fundamentals. Tilt to hear the sound open up.  
  _synth · #electro #minimal #fun · by Richard Devine_
- **Noir** — Upright bass, like a jazz bassist playing pocket grooves.  
  _sampled · #acoustic #real_
- **Ohm** — This low drone provides a broad sounding base, full of color and movement.  
  _synth · #soft #relaxing #meditation #wellness_
- **Orba** — A classic, smooth bass tone designed to fit in well with several production styles. Radiate out from the center to control volume. Tilt to open the envelope. And even add a little vibrato by rocking your finger back and forth.  
  _synth · #basic_
- **Orba 2 Bass** — An electric bass that will work well in plenty of songs.  
  _sampled · #fun #real_
- **Pieces** — Boxy and resonant, this bass provides the perfect foundation to build yourself the tallest tower in town.  
  _synth · #chill #fun_
- **Plucky Electric Bass** — A clean plucked electric bass.  
  _sampled, partial · #sample #pluck #funk #rock_
- **Revolve** — The PERFECT techno synth bass.  
  _sampled · #underground #electronic_
- **Rubber Band Bass** — Infused with the springy twang of the rubber band that's been chilling at the bottom of your junk drawer, this sound is sure to infuse some elasticity into your track. Get ready to bounce!  
  _sampled, partial · #sample #foley #real #foundsounds_
- **Skyscraper** — Dilla bass vibes, punchy and robotic, contrasting organic percussion sounds.  
  _sampled · #electronic #hiphop_
- **Slap Bass** — The perfect electric bass sound for gospel, funk, and fusion!  
  _sampled, partial · #sample #ebass #funk_
- **Slinky** — This sound was carefully crafted to embody the fluid, dynamic movement of a slinky in motion; bouncy, stretchy, and springy!  
  _synth, partial · #synth #sub #808_
- **Smoove** — 808 that allows more dynamic range/space for other instruments.  
  _sampled · #electronic #fun_
- **Soda Pop** — This bass is sure to help you make a beat as fresh as a cold can of cola on a hot summer day!  
  _synth, partial · #synth #bright #pop_
- **Sunrise** — Warm, subby, yet punchy bass that feels like a strong embrace.  
  _sampled · #electronic #hiphop_
- **The ATL** — A big n' boomy bass.  
  _sampled · #hiphop #electronic_
- **Toybox** — Who let the toddlers get their hands on the Artiphon sounds again?  
  _sampled, partial · #fun #glide_
- **Upright** — A classic acoustic bass.  
  _sampled · #acoustic #real #strings_
- **Vibrato Bass** — With this preset, Vibrato will affect your note's pitch with a broad range of one semitone.  
  _synth · #gestures #vibrato_
- **Vinyl** — A synth bass with an old school attitude.  
  _sampled · #vintage #hiphop #electronic_
- **Zen** — Zone out with this ambient bass.  
  _sampled · #spacey #relaxing_

## Drums (22)

Each kit has 5 synth drums, 3 synth cymbals and 1 shaker. Left out because they rely on recorded samples: Afrobeat, Back Roads, Bossa, Chorda Drums, Clean Kit, Console, Cyberpunk, Daydream, Dragonfruit, Funk, Hand Drum, Island, Jackhammer, Jive, Junk Drawer, Lofi, Lonely Synth, Millenium, Noir, Orba 2 Drum, Retro, Revolve, The ATL, Toybox, Vinyl, Zen.

- **1981** — A vintage-sounding set of synth drums.  
  _full synth kit · #classic_
- **All Out** — Experiment with longer taps to uncover some surprises!  
  _full synth kit · #experimental_
- **Ambeeant** — Get ethereal with this set of lovely percussion sounds- both tonal and subtle at the same time.  
  _full synth kit · #ambient #dark #different #relaxing #meditation_
- **Ambient Aether** — In Ancient Philosophy and Mysticism, "Aether" was believed to be the fifth element (after earth, air, fire, and water) that filled the universe beyond terrestrial space. It was thought to be the pure, heavenly substance that made up the stars and celestial realms.  
  _full synth kit · #synth #ambient_
- **Back and Forth** — Repeat it! Over and over and over and-  
  _full synth kit · #experimental #different_
- **Bedroom** — Colorful drums with a few surprises. Play pads 5 and 6 to trigger computer-ey blip blops.  
  _full synth kit · #fun #different · by Justin Sullivan_
- **Boomy Booms** — A hard-hitting, loose-fitting kit that sounds like it's coming out of a beat-up boombox.  
  _full synth kit · #hiphop #dark #guitar · by Richard Devine_
- **Cartridge** — Your videogame drum kit. See if you can find the digital bongo!  
  _full synth kit · #videogame #fun_
- **Chill** — Pow! Zap! Click! Blit! It's an e-lec-tronic kit!  
  _full synth kit · #chill_
- **Eyes Closed** — Lose yourself in this tight electronic kit, drenched in reverb + delay.  
  _full synth kit · #ambient #challenging_
- **Fairytale** — Enter a world full of enchanted forests and mystical creatures with these percussive pearls.  
  _full synth kit · #synth_
- **Faux** — These synth drums feature oversized, open tones and a subtle reverb.  
  _full synth kit · #organic_
- **Grapefruit** — A dampened kit that fits in well with contemporary electronic music tracks.  
  _full synth kit · #tropicalhouse #fun · by Richard Devine_
- **Halo** — Halos are fun because they float. These sounds bend and buzz so they can fly around your head.  
  _full synth kit (8 of 9 voices) · #bend #buzz_
- **Micronoise** — Noise can be tuned when your ears become microscopes. Through compressing and shaping electric frequencies, these sounds will help your ears dance, and just maybe change the way you listen to the noises all around you.  
  _full synth kit · #classic #electronic #smooth_
- **Minimax** — Blend an 808 and a 909, then add a little grit for good measure, and you'd probably get something like this Minimax drum preset. This set of electronic sounds works especially well for more sparse arrangements.  
  _full synth kit · #electro #minimal #fun · by Richard Devine_
- **Ohm** — There are no hard edges on this kit. Deep tones and washy cymbals blossom with each note played.  
  _full synth kit · #soft #relaxing #meditation #wellness_
- **Orba** — An acoustic-electric hybrid kit. Try holding Pad 8 and shaking Orba from side to side. Then Bump with your other hand for a clap sound.  
  _full synth kit · #basic_
- **Pieces** — Click clack.  
  _full synth kit · #click #clack_
- **Rain Stick** — It is believed that Rain Sticks were used by indigenous peoples to summon rain for their crops during dry seasons. This Rain Stick preset works infinitely in one direction. Try Tilting your instrument in different directions to discover its behavior.  
  _synth, sparse by design (3 of 9 voices) · #percussion_
- **Slinky** — Bouncy, stretchy, and springy! Try holding Pad 8 and using the Shake gesture for a sprinkling of joy, or Bump to reveal a snappy surprise!  
  _full synth kit · #synth_
- **Soda Pop** — This kit is sure to help you make a beat as fresh as a cold can of cola on a hot summer day!  
  _full synth kit · #synth #bright #pop_
