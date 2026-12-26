# Japanese N5 and N4

[Open the app](https://pablomartinezpancorbo.github.io/Language_Learning_Sharing/JLPT_N5N4_Interactive_Cheatsheet_refined-1.html)

Learn kana, then N5 and N4 words and kanji, on a 3D walk along the Tokaido, the old road from Edo to Kyoto. Each of its 53 stations holds a small set of cards. Three barriers (Hakone, Arai and Kyoto) are 20-question tests. The study tables, games, mock exams and dictionary are still there.

## How it works

- `jlpt/engine.js`: cards, review dates, questions and tests. Cards come back after 1, 3, 7, 14, 30, 60 and 120 days.
- `jlpt/journey.js` and `journey.css`: the home screen, study sessions, stamp book and navigation.
- `jlpt/data.js`: the N5 and N4 words, kanji, grammar and memory hooks. Edit the notes in `jlpt/source`, then run `tools/build.py`.
- `jlpt/world.js`: the 3D road, drawn with three.js (kept in `jlpt/vendor`).
- The words, grammar, exams and games are in the HTML file. Edit a word there and the journey picks it up.

Progress is saved in the browser only. Settings has a backup you can copy.

There is no build step. Run the checks with `node --test tests/*.test.js`.
