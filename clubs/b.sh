#!/bin/bash
# film.js = head + shots
cat film_head.js film_body.js > film.js
timeout 90 node render.mjs --cuts 2>&1 | grep -v "404" | cut -c1-400 | head -${1:-12}
