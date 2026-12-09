# Prompt delle illustrazioni (API OpenAI)

Modello: **gpt-image-2**, formato 1024×1536, qualità high.
Metodo: prima si genera il personaggio (`00-personaggio-lucia.jpg`) con l'endpoint `images/generations`. Poi ogni scena si genera con l'endpoint `images/edits`, passando il personaggio come immagine di riferimento, così Lucia resta identica.

## Personaggio
Character design, vertical poster composition. An original cartoon character: LUCIA, a cheerful Italian nurse in her early 30s, curly dark brown hair in a messy bun held by a pencil, big round red glasses, expressive brown eyes, freckles, teal scrubs with rolled sleeves, white clogs, a hospital ID badge on a lanyard, a tiny red stethoscope around her neck. Full body, standing in a friendly heroic pose, one hand on hip, the other giving a thumbs up, big confident smile. Style: polished 3D animated feature film look, soft rounded shapes, exaggerated expressive proportions, cinematic rim lighting, vibrant saturated colors with deep teal green and warm amber accents. Clean simple soft-gradient teal background. Absolutely no text, no letters, no logos anywhere.

## Coda di stile aggiunta a ogni scena
Keep LUCIA exactly identical to the reference character (same face, curly dark bun with pencil, big round red glasses, freckles, teal scrubs, red stethoscope, white clogs, ID badge). Style: polished 3D animated feature film look, comedic exaggerated expressions, cinematic lighting, vibrant saturated colors with deep teal green and warm amber accents. Vertical 9:16 composition with clear empty space in the upper third for titles. Absolutely no text, no letters, no numbers written anywhere, no logos, no brand names.

## Scene
- **01 gancio-la-fila**: LUCIA at the front, turning to the camera with a comically shocked face, jaw dropped, glasses slipping down her nose, as behind her an endless queue of thousands of tiny candidates snakes across hills all the way to the horizon, some with backpacks, some with flasks, a few camping in tents. Morning light, epic and funny.
- **02 metodo-fotocopia**: LUCIA squinting through a giant magnifying glass at an ancient, grey, faded, crumpled photocopy so many generations old that it is just blurry smudges, a puff of dust flying off it, a cobweb on the corner, her face scrunched in confusion. Cozy messy desk at night.
- **03 metodo-caffe**: 3 a.m. in a hospital break room: LUCIA with enormous wide-awake twitching eyes and hair sticking out, vibrating with too much caffeine, next to a wobbly tower of fourteen espresso cups taller than her, a wall clock showing three o'clock, steam swirling. Hilarious.
- **04 metodo-gruppo-chat**: LUCIA half buried under an avalanche of cartoon chat bubbles, voice-message waveform bubbles and notification dots exploding out of her smartphone like a volcano, she holds the phone at arm's length with an overwhelmed grimace. Generic chat icons only, no real app logos.
- **05 metodo-portafortuna**: LUCIA covered in good-luck charms: a giant red Italian lucky horn charm around her neck, a four-leaf clover tucked behind her ear, a horseshoe in one hand, fingers crossed on the other hand, eyes squeezed shut, hopeful pout, little sparkles around her. Funny and warm.
- **06 metodo-tanto-crocette**: LUCIA lounging in a hammock strung across a hospital corridor, wearing sunglasses, sipping a drink with a tiny umbrella, totally overconfident and relaxed, while behind her a gigantic menacing stack of multiple-choice exam papers looms like a skyscraper casting a shadow over her. Comic contrast.
- **07 la-svolta-allenamento**: The turning point: LUCIA training like a boxing champion in a sports montage, sweatband on her forehead, determined fierce grin, holding a tablet showing a play-button video lesson in one hand and a smartphone with a quiz checklist with green ticks in the other, dynamic pose, motion lines, sweat drops, energetic amber backlight.
- **08 quando-vuoi-notturno**: LUCIA at home late at night after her shift, in cozy pajamas and fluffy slippers on a sofa, a sleepy cat on her lap, a tablet with a play-button video lesson on her knees, a mug of chamomile, the moon and stars in the window, she smiles satisfied and relaxed. Warm lamp light.
- **09 in-tantissimi**: LUCIA high-fiving a lively group of diverse original nurse colleagues in a bright hospital break room, laptops and tablets on the table, everyone laughing and celebrating, confetti made of tiny check marks floating in the air. Joyful team energy.
- **10 il-giorno-della-prova**: Exam day: LUCIA walks into a grand sunlit exam hall like a superhero, a surgical gown fluttering behind her like a cape, chin up, confident smile, other candidates at their desks turning their heads in amazement, golden rays of light, slow-motion hero shot.
- **11 finale-cta**: LUCIA on the lower right of the frame, winking and pointing up with both index fingers toward a large completely empty area in the upper two thirds of the image, clean soft deep teal green gradient background with subtle amber light glow, lots of negative space for text and a QR code.

## Idee per scene in più
- Lucia che dorme sul libro con un post-it in fronte.
- Lucia che fa la "danza della vittoria" con le ciabatte da reparto.
- Lucia che consegna il compito e lancia la penna come un microfono.
