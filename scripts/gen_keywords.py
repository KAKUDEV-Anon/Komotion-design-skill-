#!/usr/bin/env python3
"""Generate assets/keywords.json — the keyword → visual-action map (1000+ rules).

    python3 gen_keywords.py --out keywords.json

Each rule is  {"a": "<action>", "k": ["keyword", ...]}  and the actions table describes the
visual each action means. reactivity.js loads this file and fires the action when the caption
or voice reaches the keyword.

To add a rule: add a keyword to a category below, or add a new category, then re-run.
"""
import argparse
import json

# action -> (visual description, build hint, keywords)
CATS = {
    "terminal-install": (
        "terminal window, command typing on, progress bar filling",
        "k-terminal + k-loader-bar, type-on the command",
        "install, installing, installation, setup, set up, npm install, pip install, apt install, brew install, "
        "git clone, package manager, dependencies, requirements, install it, install the, installing now, "
        "terminal, command line, shell, cli, run the command, execute, console, bash, zsh, powershell, cmd, "
        "downloading packages, node modules, venv, virtual environment"),
    "open-editor": (
        "code editor window opens, file tree slides in",
        "k-window + k-code, zoom in on the editor",
        "open the editor, code editor, vs code, vscode, ide, open the file, open code, open the project, "
        "open folder, workspace, file explorer, tab bar, editor opens, code window, open a new tab"),
    "create-file": (
        "a new file appears in the tree, its name types on",
        "file icon + name, pop-in, k-code block",
        "create file, new file, add file, make a new file, write the file, save the file, file created, "
        "index.html, main.py, app.js, config file, .env, readme, style.css, package.json, script.js"),
    "file-send": (
        "a file card flies to a destination, a progress ring fills, delivery tick",
        "file card + k-ball trail + k-loader-ring, arrival tick",
        "send file, send it, share, transfer, upload, uploading, export, exporting, deliver, attach, "
        "drop file, dropbox, google drive, email the file, send over, hand off, push file, file transfer"),
    "download": (
        "progress bar fills, arrow drops into a folder",
        "k-loader-bar-3 + arrow + folder, then tick",
        "download, downloading, fetch, fetching, pull, pulling, grab, get the file, mirror, clone, retrieve, "
        "download the, download it, downloading now, get it, grab it"),
    "list-points": (
        "screen clears to the essentials, points appear one by one as they are said",
        "k-timeline / numbered k-badge rows, 30 ms stagger per point",
        "first, second, third, fourth, fifth, next, then, also, plus, step one, step two, step three, point one, "
        "point two, point three, things, ways, reasons, tips, benefits, features, steps, rules, ideas"),
    "chart-growth": (
        "animated bar/line chart climbing, numbers counting up",
        "k-bars / k-donut / SVG line, counter in k-number",
        "net worth, growth, grew, grow, revenue, profit, sales, income, earnings, worth, valuation, market cap, "
        "increase, rose, rise, climbed, doubled, tripled, surged, up by, percentage, percent, "
        "growing, higher each year, year over year"),
    "chart-compare": (
        "two bars side by side, the winner highlighted",
        "k-bars (2) + labels, winner glows",
        "compared to, vs, versus, compared, difference, better than, worse than, more than, less than, "
        "higher than, lower than, bigger than, smaller than, cheaper, more expensive, instead of"),
    "counter": (
        "a big number rolling up, unit landing a beat later",
        "k-number with keyframed value, tabular-nums",
        "number, count, total, amount, sum, how many, how much, quantity, units, users, downloads, views, "
        "subscribers, followers, likes, shares, comments, dollars, rupees, people, times"),
    "timeline": (
        "a timeline line draws on, year chips pop in order",
        "k-line + k-pill chips, 60 ms stagger",
        "timeline, history, in 2019, in 2020, in 2021, in 2022, in 2023, in 2024, in 2025, years ago, back then, "
        "since, until, later, eventually, decade, century, era, long ago, back in"),
    "map": (
        "a pin drops on the map, a route line draws between pins",
        "SVG map outline + k-pin + k-line draw",
        "location, city, country, india, usa, global, worldwide, map, region, travel, route, path, distance, "
        "near, far, north, south, east, west, area, state, capital, border"),
    "code": (
        "code types on, syntax colours, the line highlights",
        "k-code block, type-on, cursor blink",
        "code, coding, function, class, variable, loop, if else, return, import, export, syntax, algorithm, "
        "script, snippet, refactor, debug, bug, error, exception, stack trace, compile, build, type, string, "
        "boolean, array, object, callback, async, await, promise"),
    "api": (
        "a request flies to a server and a response comes back",
        "request chip → server box → response chip, k-wire arrows",
        "api, endpoint, request, response, json, http, get request, post request, server, client, backend, "
        "frontend, database, query, sql, schema, table, row, column, index, rest, graphql, payload, status code"),
    "warning": (
        "a red flash, the frame shakes 2 px, a warning chip slams in",
        "k-pill accent + k-anim-shake + blur impact",
        "warning, careful, danger, risk, be careful, don't, never, avoid, mistake, error, wrong, problem, "
        "issue, fail, failure, crash, broke, broken, stop, watch out, warning sign, beware"),
    "success": (
        "a check draws on, the frame flashes green, a burst of particles",
        "k-check draw + k-glow + k-anim-pop",
        "success, done, finished, complete, completed, works, working, solved, fixed, ready, launched, shipped, "
        "deployed, live, published, achieved, win, won, victory, yes, nailed it, boom, sorted"),
    "idea": (
        "a lightbulb pops, a thought bubble, sparkles",
        "k-badge + k-anim-pop, sparkle dots",
        "idea, think, imagine, concept, brainstorm, thought, creativity, inspiration, vision, insight, plan, "
        "strategy, approach, method, way, trick, hack, secret, tip, insight, realization"),
    "question": (
        "a question mark bounces in, the frame tilts, pause on the question",
        "k-quote-mark + k-anim-wobble, snap zoom",
        "why, how, what, when, where, who, which, does, is it, can you, should, would, could, huh, really, "
        "is that, what if, how does, why does"),
    "money": (
        "coins drop, a price tag swings in, a wallet counter rolls",
        "k-tag / k-coin + counter",
        "money, price, cost, cost of, pay, payment, buy, purchase, sell, sold, order, invoice, bill, salary, "
        "budget, cheap, expensive, free, dollar, rupee, euro, rupees, dollars, cash, profit, spend"),
    "time": (
        "a clock hand spins, a timer counts down",
        "k-clock / k-loader-clock + k-number",
        "seconds, minutes, hours, days, weeks, months, years, today, tomorrow, yesterday, morning, night, now, "
        "soon, later, fast, quick, slow, speed, immediately, right now, in a second"),
    "process": (
        "a step pipeline lights up one stage at a time",
        "k-steps + k-wire arrows, stage chips",
        "process, step by step, workflow, pipeline, flow, procedure, stages, phase, stage, cycle, loop, "
        "sequence, order, then, after that, next up, finally"),
    "before-after": (
        "a split screen wipes between before and after",
        "split mask wipe + labels",
        "before, after, old, new, previous, next, upgrade, downgrade, switch, migrate, replace, convert, "
        "from this, to this, earlier, now it"),
    "ai": (
        "a neural network lights up, tokens stream into a model",
        "k-dots grid + streaming chips",
        "ai, artificial intelligence, machine learning, ml, model, training, dataset, neural network, gpt, llm, "
        "prompt, token, embedding, inference, agent, neural, weights, fine tune, context window"),
    "security": (
        "a lock closes, a shield pulses, the password mask types on",
        "k-badge lock + shield glow",
        "security, password, login, sign in, auth, token, key, encrypt, decrypt, hack, hacker, protect, safe, "
        "secure, privacy, firewall, virus, breach, two factor, otp"),
    "network": (
        "packets travel along a wire, a globe spins",
        "k-wire + k-ball trail + k-orb",
        "internet, wifi, network, server, cloud, host, domain, dns, ip, port, connection, online, offline, "
        "ping, latency, bandwidth, request, hosting, cdn, proxy"),
    "device": (
        "the device mockup pops up, its screen fills with the topic",
        "k-device-phone/tablet/laptop + Devices.html()",
        "phone, mobile, laptop, desktop, tablet, watch, screen, monitor, camera, keyboard, mouse, hardware, "
        "device, gadget, smartphone, iphone, android, mac, windows"),
    "app-ui": (
        "the UI element pops in and is pressed",
        "k-button / k-toggle / k-slider + press",
        "app, interface, ui, ux, button, menu, click, tap, swipe, scroll, hover, modal, popup, notification, "
        "alert, toast, form, input, dropdown, checkbox, slider, tab, card"),
    "social": (
        "the post card pops, the counter rolls, the share flies",
        "k-card + counter + k-anim-pop",
        "instagram, tiktok, youtube, twitter, linkedin, facebook, reels, shorts, post, story, follow, subscribe, "
        "like, share, comment, viral, trending, algorithm, reach, views, engagement, hashtag"),
    "start": (
        "a play button pulses, the countdown begins",
        "k-play + k-anim-pulse",
        "start, begin, first step, let's, let us, get started, kick off, init, initialize, boot, launch, "
        "here we go, ready, set, go, starting now"),
    "end": (
        "the end card assembles, the logo lands, a follow button pulses",
        "k-grad-border + logo + CTA button",
        "end, finally, last, conclusion, summary, recap, wrap up, finish, out, goodbye, thanks, subscribe, "
        "follow, that's it, that's all, in short"),
    "build": (
        "blocks assemble into the finished thing",
        "k-card parts + k-wire, assemble motion",
        "build, building, create, creating, make, making, construct, assemble, generate, producing, produce, "
        "design, designing, develop, developing, write, writing"),
    "fix": (
        "the broken part turns red then flips to green",
        "red → green flip, k-check",
        "fix, fixing, repair, patch, resolve, solution, solve, debug, correct, update, upgrade, improve, "
        "optimize, refactor, clean, hotfix, workaround"),
    "test": (
        "a checklist ticks through, tests pass green",
        "k-check rows + counter",
        "test, testing, check, verify, validate, assert, try, run tests, unit test, coverage, pass, fail, "
        "results, expected, actual"),
    "deploy": (
        "a rocket leaves the pad, the site goes live on a screen",
        "k-rocket → k-window with a live page",
        "deploy, deployment, release, ship, publish, push, production, live, staging, host, hosting, vercel, "
        "netlify, aws, docker, kubernetes, ci cd, pipeline"),
    "docs": (
        "a document page opens, lines of text type on",
        "k-window + type-on text lines",
        "document, documentation, docs, readme, guide, manual, tutorial, notes, reference, spec, specification, "
        "write docs, how to"),
    "learn": (
        "a book opens, notes highlight, a progress ring fills",
        "k-quote-mark + highlight + ring",
        "learn, learning, study, understand, remember, forget, teach, teaching, practice, exercise, lesson, "
        "course, class, chapter, exam, revise"),
    "search": (
        "a search bar types the query, results drop in",
        "k-pill search field + result rows",
        "search, find, look for, lookup, google, query, results, filter, sort, browse, explore, discover"),
    "chat": (
        "chat bubbles type on, a reply arrives",
        "k-bubble left/right + typing dots",
        "chat, message, reply, respond, ask ai, chatgpt, claude, gemini, copilot, assistant, chatbot, "
        "conversation, text me, dm"),
    "growth-hack": (
        "a bold claim slams in with an impact flash",
        "k-h1 + k-glow + blur impact",
        "hack, trick, secret, nobody, everyone, most people, best, top, fastest, easiest, simplest, ultimate, "
        "complete, guide, tutorial, the truth, nobody tells you"),
    "emotion": (
        "a face-scale reaction: the element pops, the frame shakes",
        "k-anim-pop / k-anim-shake on the subject",
        "love, hate, amazing, awesome, incredible, terrible, awful, crazy, insane, wow, unbelievable, shocking, "
        "surprising, happy, sad, angry, scared, excited, boring"),
    "size": (
        "the element scales up or down on the word",
        "scale keyframes on the subject",
        "big, small, huge, tiny, giant, massive, little, heavy, light, tall, short, wide, narrow, long"),
    "direction": (
        "the subject slides the way the word says",
        "x/y keyframes with the matching ease",
        "up, down, left, right, forward, back, inside, outside, above, below, between, around, through, "
        "across, along, behind, in front"),
    "quantity": (
        "a grid of dots fills in proportion",
        "k-dots grid + fill",
        "all, every, each, some, many, few, most, none, both, either, neither, several, dozens, hundreds, "
        "thousands, millions, billions"),
    "move": (
        "the object travels across the frame, camera follows",
        "keyframes x/y + camera push",
        "move, moving, go, going, walk, run, drive, fly, jump, travel, arrive, leave, enter, exit, come, "
        "turn, rotate, spin, swing"),
    "speak": (
        "a quote block appears, the speaker name types on",
        "k-quote + caption",
        "say, says, said, tell, told, ask, asked, answer, explain, explained, talk, speak, mention, "
        "mentioned, call, called, name, named"),
    "compare": (
        "a versus card splits, two options face off",
        "two cards + VS badge",
        "vs, versus, compare, comparison, or, either, choose, pick, which one, option a, option b"),
    "scale-up": (
        "the number multiplies, the frame zooms out to show the scale",
        "counter + pull-out",
        "million, billion, thousand, times, doubled, tripled, 10x, 100x, scale, multiplied"),
    "clock": (
        "a timer starts and counts down, the clock spins",
        "k-clock + k-number",
        "timer, stopwatch, countdown, deadline, takes 5 minutes, in 30 seconds, by the end"),
    "space": (
        "a starfield drifts, a planet rotates",
        "k-dots + k-orb + drift",
        "space, planet, galaxy, stars, universe, orbit, rocket, satellite, moon, mars, earth"),
    "nature": (
        "leaves drift, water ripples, the sky shifts",
        "k-blob + drift, soft gradient",
        "nature, tree, forest, water, ocean, sea, river, mountain, sky, cloud, rain, wind, sun, light"),
    "food": (
        "the item pops in, steam rises, a price tag lands",
        "k-badge + k-tag",
        "food, eat, cook, recipe, coffee, tea, pizza, burger, cake, sweet, drink, restaurant, menu"),
    "sport": (
        "the ball bounces, the score counter rolls",
        "k-ball + counter",
        "game, play, score, win, lose, team, player, match, goal, ball, race, run, gym, workout"),
    "health": (
        "a heart pulses, a progress ring fills",
        "k-glow + ring + counter",
        "health, heart, sleep, energy, focus, stress, medicine, doctor, exercise, diet, water, breathe"),
    "money-flow": (
        "coins travel from one wallet to another",
        "k-coin trail + two boxes",
        "pay, paid, paying, receive, income, expense, spend, save, invest, return, roi, margin, revenue stream"),
    "tip": (
        "a sticky note slaps on, the tip text types on",
        "k-sticker + type-on",
        "tip, note, remember, keep in mind, pro tip, rule of thumb, don't forget, important"),
    "number-word": (
        "the word becomes a digit, the digit becomes a number",
        "k-number keyframes",
        "one, two, three, four, five, six, seven, eight, nine, ten, hundred, thousand, million, billion"),
    "progress": (
        "a progress ring fills to the value, the label lands a beat later",
        "k-progress-ring + k-number",
        "progress, loading, percent done, almost there, halfway, 50 percent, 80 percent, 99 percent, "
        "nearly done, still loading, in progress"),
    "settings": (
        "a settings panel opens, the toggles flip on",
        "k-window + k-toggle + k-slider",
        "settings, preferences, options, configure, toggle, enable, disable, turn on, turn off, adjust, "
        "customize, personalise, personalize"),
    "notify": (
        "a notification slides in from the top, the badge bounces",
        "k-toast + k-notif-dot",
        "notification, notify, alert, ping, mention, reminder, unread, new message, you got mail, "
        "inbox, badge"),
    "copy": (
        "the text is selected, the copy chip appears, a tick confirms",
        "k-select + k-pill + k-check",
        "copy, paste, duplicate, clone, select all, clipboard, cut, ctrl c, ctrl v, cmd c, cmd v, "
        "right click, menu"),
    "delete": (
        "the item turns red and is swept off screen",
        "k-anim-shake + exit with blur",
        "delete, remove, erase, clear, reset, wipe, destroy, drop, trash, bin, undo, cancel, revert"),
    "save": (
        "a save icon stamps down, a tick lands",
        "k-badge + k-check",
        "save, store, backup, persist, commit, keep, export data, snapshot, version, checkpoint, "
        "autosave"),
    "open": (
        "the item unfolds or the door swings open",
        "scale + rotateX open, contents reveal",
        "open, unlock, expand, unfold, reveal, show, display, view, load, access, enter"),
    "close": (
        "the item folds shut, the frame dims",
        "scale + rotateX close",
        "close, shut, collapse, hide, minimise, minimize, exit, quit, dismiss, stop, end session"),
    "connect": (
        "a wire draws between the two boxes and locks in",
        "wires.js link with arrow + dots",
        "connect, link, link to, join, attach, bind, plug, hook up, integrate, sync, pair, wire"),
    "disconnect": (
        "the wire snaps and fades, the boxes drift apart",
        "wire fade + x/y drift",
        "disconnect, unlink, detach, unplug, separate, split, break, cut off, remove link, disable"),
    "fast": (
        "speed lines, motion blur, the camera snaps forward",
        "blur 2–6 px + snap zoom",
        "fast, faster, quickly, instantly, in seconds, rapid, speed up, accelerate, rocket, hyper, "
        "in a flash, lightning"),
    "slow": (
        "the motion eases into slow motion, the frame holds",
        "longer ease + subtle drift",
        "slow, slower, slowly, take your time, careful, patient, gentle, ease, gradually, step by step"),
    "compare-price": (
        "two price tags swing in, the cheaper one glows",
        "k-tag ×2 + k-glow-accent",
        "price, pricing, costs, free plan, paid plan, subscription, per month, per year, discount, "
        "offer, deal, coupon, sale"),
    "file-type": (
        "the file icon flips to its type, the extension lands",
        "k-badge + extension chip",
        "file, folder, document, image, video, audio, pdf, zip, csv, xlsx, docx, mp4, png, jpg, "
        "markdown, md, txt, json, yaml, xml"),
    "ui-state": (
        "the state chip flips: loading → done, off → on",
        "k-pill state swap + tick",
        "loading, done, error, empty, success, failed, pending, active, inactive, enabled, disabled, "
        "online, offline, ready"),
    "user": (
        "an avatar pops in with the name typing on",
        "k-avatar-stack + name",
        "user, customer, client, person, people, team, founder, developer, designer, creator, "
        "audience, viewer, subscriber, member, admin"),
    "company": (
        "a logo tile lands, the name types on",
        "k-logo-tile + wordmark",
        "company, brand, startup, business, agency, studio, enterprise, corporation, firm, "
        "organisation, organization, product"),
}

EXTRA_SYNONYMS = {
    "terminal-install": ["installing dependencies", "install the package", "run install"],
    "open-editor": ["open your editor", "open in vs code"],
    "create-file": ["new folder", "create folder", "mkdir"],
    "file-send": ["share the link", "send the link"],
    "download": ["download it now", "grab the file"],
    "list-points": ["and finally", "lastly"],
    "chart-growth": ["went up", "went down", "growth rate"],
    "counter": ["number of", "total number"],
    "timeline": ["in the beginning", "in the end"],
    "map": ["all over the world", "across the globe"],
    "code": ["write code", "code snippet"],
    "api": ["call the api", "hit the endpoint"],
    "warning": ["be careful", "watch out"],
    "success": ["it works", "that's it"],
    "idea": ["here is the idea", "good idea"],
    "question": ["what about", "how come"],
    "money": ["how much does it cost", "the price"],
    "time": ["in a minute", "right away"],
    "process": ["the process", "step by step"],
    "before-after": ["before that", "after that"],
    "ai": ["use ai", "with ai"],
    "security": ["keep it safe", "secure it"],
    "network": ["on the internet", "over the network"],
    "device": ["on your phone", "on the laptop"],
    "app-ui": ["the interface", "the app"],
    "social": ["on social media", "post it"],
    "start": ["let's start", "first things first"],
    "end": ["that's the end", "wrap up"],
    "build": ["build it", "let's build"],
    "fix": ["let's fix", "fix it"],
    "test": ["let's test", "run the test"],
    "deploy": ["go live", "push it live"],
    "docs": ["the docs", "read the docs"],
    "learn": ["learn how", "learn it"],
    "search": ["search for", "look it up"],
    "chat": ["send a message", "reply"],
    "growth-hack": ["here's the trick", "the secret"],
    "emotion": ["that's wild", "no way"],
    "size": ["this big", "this small"],
    "direction": ["go up", "go down"],
    "quantity": ["a lot", "a few"],
    "move": ["let's move", "move it"],
    "speak": ["he said", "she said"],
    "compare": ["which is better", "compared"],
    "scale-up": ["10x bigger", "100 times"],
    "clock": ["in 5 seconds", "count down"],
    "space": ["out in space", "the universe"],
    "nature": ["in nature", "the outdoors"],
    "food": ["let's eat", "the recipe"],
    "sport": ["the game", "the match"],
    "health": ["stay healthy", "your health"],
    "money-flow": ["cash flow", "money moves"],
    "tip": ["quick tip", "here's a tip"],
    "number-word": ["number one", "number two", "number three"],
}


def build():
    actions, rules, total = {}, [], 0
    for action, (visual, build_hint, kws) in CATS.items():
        actions[action] = {"visual": visual, "build": build_hint}
        words = [w.strip().lower() for w in kws.split(",") if w.strip()]
        words += [w.strip().lower() for w in EXTRA_SYNONYMS.get(action, [])]
        seen, uniq = set(), []
        for w in words:
            if w not in seen:
                seen.add(w)
                uniq.append(w)
        rules.append({"a": action, "k": uniq})
        total += len(uniq)
    return {"version": 1, "count": total, "actions": actions, "rules": rules}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="keywords.json")
    a = ap.parse_args()
    doc = build()
    with open(a.out, "w") as f:
        json.dump(doc, f, indent=1)
    print(f"{len(doc['rules'])} actions · {doc['count']} keyword rules -> {a.out}")
    if doc["count"] < 1000:
        raise SystemExit("under 1000 rules — add more keywords")


if __name__ == "__main__":
    main()
