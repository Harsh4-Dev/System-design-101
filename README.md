<p align="center"><img src="docs/title.webp" alt="Inkwork: a stone arch opens onto a town drawn in ink" width="100%"></p>

<h3 align="center">Build the internet by hand.</h3>

<p align="center">
A game that teaches real system design, the part that college usually leaves out.<br>
It starts with two houses and one wire. It ends with a system that spans the world.
</p>

<p align="center">
<a href="#play">Play</a> &nbsp;·&nbsp;
<a href="#how-it-teaches">How it teaches</a> &nbsp;·&nbsp;
<a href="#what-you-learn">What you learn</a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/world-dark.webp">
  <img src="docs/world-light.webp" alt="The finished world from far above: three shores joined by cables under the sea" width="100%">
</picture>
<p align="center"><sub>The finished world: three shores, joined by cables under the sea. Every seed grows a different land.</sub></p>

<p align="center"><img src="docs/wire.svg" alt="" width="70%"></p>

## How it teaches

<table>
<tr>
<td width="50%" valign="top">
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/step-dark.webp"><img src="docs/step-light.webp" alt="A step of the story beside a row of servers"></picture>
<b>One step at a time.</b> A teacher explains each idea in plain words, then names it and tells you which standard, paper or book it comes from.
</td>
<td width="50%" valign="top">
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/inside-dark.webp"><img src="docs/inside-light.webp" alt="Inside a switch: messages move between four houses while a table fills up"></picture>
<b>Look inside.</b> Every machine opens. Watch its parts move, then go deeper into any of them.
</td>
</tr>
<tr>
<td width="50%" valign="top">
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/code-dark.webp"><img src="docs/code-light.webp" alt="The code editor with a solved exercise"></picture>
<b>Write it yourself.</b> 39 coding exercises in JavaScript or Python, with examples, tests, and hints when you get stuck.
</td>
<td width="50%" valign="top">
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/ask-dark.webp"><img src="docs/ask-light.webp" alt="A quick question about switches and routers, answered"></picture>
<b>Check yourself.</b> Short questions, with the reason behind each answer. Real load runs through whatever you build, so you see at once if it holds.
</td>
</tr>
</table>

Prefer to lean back? Press **Watch**. The story then plays by itself like a course: it speaks, builds, opens the machines and
writes the code. Pause it at any time and take over.

<p align="center"><img src="docs/wire.svg" alt="" width="70%"></p>

## Play

You need [Node.js](https://nodejs.org) and a browser with WebGL 2.

```sh
node serve.mjs
```

Then open <http://127.0.0.1:5173>. On Windows you can double-click `start.cmd` instead.

| | |
| --- | --- |
| **Join two machines** | Drag from one to the other |
| **Change a machine** | Tap it |
| **Look inside** | Tap the dot above it |
| **Move around** | WASD or arrows to walk, drag to look, scroll to zoom |
| **Chapters, exercises, seeds** | The arch at the top left |
| **Story mode** | The play button at the top right, Space to pause |

The game saves by itself. A link carries its world, for example `#seed=silver-arch-1983`.

<p align="center"><img src="docs/wire.svg" alt="" width="70%"></p>

## What you learn

| | Chapter | Ideas |
| ---: | --- | --- |
| 1 | **One wire** | Bits, checksums, switches, routers, IP, TCP |
| 2 | **Names and handshakes** | DNS, TLS, HTTP, QUIC, NAT |
| 3 | **One big machine** | Queues, latency, event loops, bottlenecks, Little's law |
| 4 | **Many small ones** | Load balancers, health checks, horizontal scaling |
| 5 | **How machines ask** | REST, GraphQL, RPC, WebSocket, idempotence |
| 6 | **The truth** | Databases, indexes, transactions, write-ahead logs |
| 7 | **Remembering** | Caches, LRU, invalidation, thundering herds |
| 8 | **Closer** | CDNs, object storage, consistent hashing, streaming |
| 9 | **Boxes** | Containers, Kubernetes, autoscaling, canary releases |
| 10 | **Two copies** | Replication, consensus, quorums, CAP |
| 11 | **Cut in pieces** | Sharding, NoSQL, LSM trees, Bloom filters, two-phase commit |
| 12 | **Later** | Queues, logs, the outbox, sagas |
| 13 | **The door** | Gateways, rate limits, tokens, zero trust |
| 14 | **When others fail** | Circuit breakers, tracing, error budgets, tail latency |
| 15 | **Finding and guessing** | Search, column stores, GPUs, batching, embeddings, RAG |
| 16 | **The whole world** | Regions, BGP, CRDTs, failover, chaos engineering |

After that, eight people ask you to design something for them: short links, a chat, a feed, video, taxis, payments,
a search engine and an assistant.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/home-dark.webp">
  <img src="docs/home-light.webp" alt="The home town at the end of the last chapter, full of machines" width="100%">
</picture>
<p align="center"><sub>Home, at the end of the last chapter.</sub></p>
