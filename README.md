<p align="center"><img src="assets/banner.svg" alt="term-tasks" width="100%"></p>

[![CI](https://github.com/oyedelemartins480-lab/term-tasks/actions/workflows/ci.yml/badge.svg)](https://github.com/oyedelemartins480-lab/term-tasks/actions/workflows/ci.yml) ![Python 3.10+](https://img.shields.io/badge/Python%203.10%2B-5eead4?style=flat&labelColor=0e131b) ![SQLite](https://img.shields.io/badge/SQLite-5eead4?style=flat&labelColor=0e131b) [![MIT](https://img.shields.io/badge/licence-MIT-8b98a9?style=flat)](LICENSE)

A to-do list that takes one letter to open. Type the task the way you'd say it; tags, dates and urgency are picked out of the sentence.

```console
$ t add Submit CSC201 assignment @school due:tomorrow !
Added 1: Submit CSC201 assignment

$ t add Renew domain @wmars due:+2w
Added 2: Renew domain

$ t add Call the venue @event due:fri
Added 3: Call the venue

$ t
  1 ! Submit CSC201 assignment  tomorrow    @school
  3   Call the venue            Fri         @event
  2   Renew domain              30 Dec      @wmars
  4   Back up laptop

4 open

$ t done 3
Done: Call the venue
```

In a real terminal, overdue tasks are red and today's are yellow.

## Install

```bash
pip install git+https://github.com/oyedelemartins480-lab/term-tasks
```

The command is `t`. Your tasks live in one SQLite file, `~/.term-tasks.db`. Set `TERM_TASKS_DB` to put it elsewhere, such as a synced folder.

## Commands

| Command | What it does |
| --- | --- |
| `t` | Show open tasks |
| `t add Read chapter 4 @csc201 due:fri !` | Add one |
| `t ls school` | Only tasks tagged `@school` |
| `t done 3 5` | Finish tasks 3 and 5 |
| `t undo 3` | Reopen a task |
| `t rm 3` | Delete it |
| `t week` | What you finished in the last 7 days |
| `t clear` | Forget finished tasks |

**Dates:** `today`, `tomorrow`, `fri`, `+3d`, `+2w` or `2026-12-25`. Saying `fri` on a Friday means next Friday.

**Order:** urgent first, then by due date, then everything undated.

In some shells a bare `!` is special. In bash it is fine with spaces around it, as shown here.

## Choices I made

- **Short numbers.** Most task apps count up forever until you are typing `done 1847`. This one reuses the lowest free number.
- **`t week` exists** because a list that only shows what's left makes a good week feel like a bad one.
- **SQLite over a JSON file.** A crash while writing can leave a JSON file half-written. SQLite either saves the change or doesn't.
- **`today` is passed in, not looked up deep in the code.** That is why the tests can pretend it is always Wednesday 16 December 2026.

## Licence

MIT. See [LICENSE](LICENSE).

---

Built by [Martins Oyedele](https://wmars.live) in Lagos, Nigeria.
