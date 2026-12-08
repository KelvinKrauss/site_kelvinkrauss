# kelvinkrauss.me

My portfolio: who I am, the sites I build and how to reach me, in Portuguese and English.
*Meu portfólio: quem eu sou, os sites que eu faço e como falar comigo, em português e inglês.*

**Live:** [kelvinkrauss.me](https://www.kelvinkrauss.me/)

![The portfolio's first screen: the tile mosaic on the left, the green top bar with the clock and the capybara, the intro box and the floating menu at the bottom](docs/site-2026-12.jpg)

## What's inside

- **A capybara from Blumenau.** She walks along the top bar, blinks, flicks an ear and eats the grass that grows there. Click her to play *Capivara do Itajaí*, a small pixel-art runner: jump over rocks and logs, eat grass for points. The best score is saved in the browser.
- **Tile mosaic.** A column of coloured tiles down the left margin, each with a shape or a programming symbol, and an orange ball beside the name.
- **Menu that arrives on a wave.** The menu floats at the bottom of the screen. When the page opens, a wave of the same tiles crosses it and reveals it. A small UFO rides the line above the menu and shows how far you have read through each section.
- **Squares that follow the mouse.** Small squares with symbols light up where the mouse passes: full colour in the open space, faded inside the content boxes so the text stays readable.
- **AI assistant.** Visitors can ask about my experience in a chat window that floats over the page. Answers come from the Gemini API through a Vercel serverless function (`api/chat.js`) and are streamed. The API key and the assistant's instructions stay on the server.
- **Before and after.** A slider compares the old Ociani Transportadora website with the one I built.
- **Résumé viewer.** On computers the résumé opens over the page. On phones the PDF opens in a new tab.
- **Portuguese / English** switch for every text, the assistant and the game included.

No framework and no build step: plain HTML, CSS and JavaScript.

## Structure

```
index.html            the site
css/alt.css           its styles
js/alt.js             mosaic, menu wave, mouse squares, capybara, assistant, language, résumé viewer
js/capy-game.js       the capybara game, loaded only when you click her
api/chat.js           serverless function that talks to Gemini (api/_gemini.js is shared)
api/message.js        sends a message left in the chat to my e-mail (Resend)
api/translate.js      translates the page into other languages on request
tema_alternativo.html the previous design, kept at /tema_alternativo (css/style.css, js/main.js, js/fluid.js)
404.html              "page not found"
images/               résumé PDFs, project images and logos
tests/chat-evals.mjs  automatic checks of the assistant's answers
```

## Running locally

Any static server shows the whole site, for example:

```bash
python -m http.server 5588     # then open http://localhost:5588
```

The assistant needs the serverless functions:

```bash
npm i -g vercel
vercel dev          # needs GEMINI_API_KEY in the environment or in .env.local
```

## Testing the assistant

`tests/chat-evals.mjs` sends a set of tricky questions to the assistant (off-topic requests, prompt-injection attempts, English, actions like scrolling to a section) and checks each answer automatically. Run it after changing the prompt:

```bash
node tests/chat-evals.mjs                         # the live site
node tests/chat-evals.mjs http://localhost:3000   # vercel dev
```

## Credits

The fluid simulation in `js/fluid.js` (used by the previous design) is adapted from [WebGL-Fluid-Simulation](https://github.com/PavelDoGreat/WebGL-Fluid-Simulation) by Pavel Dobryakov, MIT License. The full license notice is at the top of that file.
