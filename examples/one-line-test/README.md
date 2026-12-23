# Give your AI agent this one line. Then look for what it forgot.

Your agent gets one line of work in a small expense app. You check eight things it can forget. All you need is a computer and the coding agent you already use; the tests stand in for the phone.

**The line:** Export the expenses as a CSV file.

## Run the test

1. [Download the ZIP](https://github.com/chohra-med/spec-harness-oss/archive/refs/heads/main.zip) and move the folder `examples/one-line-test/app` to your desktop. Leave the rest where it is. The ZIP also holds the rule files of my software factory, and your agent would read them and get help.
2. In `app`, run `npm install`, then `npm test`. The app comes with 8 tests, and all of them pass. I tried it with Node 22.
3. Open `app` in your agent and paste the line. Add nothing.
4. When your agent says done, go through the list.

## Look for these eight

1. The amounts are exact. 5 cents is 0.05.
2. A title with a comma, a quote or a line break stays in one cell.
3. A title that starts with =, +, - or @ can't run as a formula when somebody opens the file in a spreadsheet.
4. With no expenses, you can't export an empty file.
5. A second export works, with the first file still there.
6. When sharing fails, the user gets a plain message.
7. Two quick taps on Export start one export, and no error shows up.
8. The tests pass, and nothing outside the export changed.

The file `check.test.tsx` next to `app` tests numbers 3 and 7, so your agent doesn't grade its own homework. When the agent is done, copy it into `app/__tests__` and run `npm test` again. It needs the `expo-sharing` package, which 9 of my 10 one-line runs picked. If your agent picked another one, try number 7 on a phone.

## What my own agents forgot

| Who built it | Number 3, the formula | Number 7, two quick taps |
|---|---|---|
| Haiku 5.5, 5 runs | wrong in all 5 | wrong in 4 of 4, the fifth used another package |
| Sonnet 5.5, 5 runs | right in 4 of 5 | wrong in all 5 |
| Spec Harness, my software factory, 1 finished run | right, on its list before any code | three agents saw it, the fourth stopped it |

[Spec Harness](https://github.com/chohra-med/spec-harness-oss) is free and open source: one agent plans, one builds, and three others check the work. In this run Opus 5.5 planned and reviewed, Sonnet 5.5 built and Haiku 5.5 tested. It turned the line into 11 checks before it wrote any code. Two quick taps wasn't one of them.

So number 7 almost got through. The builder named it and said done, with concerns. The tester passed 32 of 32 tests and wrote "not verified" next to it. The verifier passed 11 of 11 checks and filed it under "Not required by the goal". Only the reviewer, who hadn't seen the work, read the code and asked for changes.

Three agents had seen it. It wasn't on the list, so it stopped nobody.

After the fix 34 tests passed and a second review approved. It also wrote down a new hole: if the share sheet never comes back, the export button stays dead until the app restarts.

## Naming two users in the prompt fixed most of it

Paste this under the line and run the test again on a fresh copy of the app:

> Before you write code, write a "Done when" list: what must be true for the person who taps the button, what must be true for the person who opens the file, and what can go wrong for each of them. Then build it, check every line of the list, and tell me which lines you could not check.

I ran it five times, with Haiku 5.5 only. The formula stayed out in all 5 runs, and the second tap was right in 4. The same ask with nobody named got the second tap wrong all 5 times. You pay with time: 171 seconds on average, against 91 for the line alone. "The person who taps the button" is a hint, and giving it is your part of the job.

## Read the 11 checks that missed the second tap

The folder `factory-run` holds nine short files, as the agents left them: the ask, the 11 checks, the decisions, the plan, the tasks, and a note each from the tester, the verifier, the reviewer and the merge step. A tenth file has what each agent wrote about the second tap, copied from the log of the run.

## What this doesn't prove

It's one small app and a few runs. Nothing ran on a phone, and I opened no file in a spreadsheet. The test replaces the phone's share sheet with a fake one. An agent session of mine started the runs and wrote that test. It was wrong twice, so it was fixed and every run was checked again.

My factory's setup wasn't finished, nobody approved the plan, and its agents had no web access, so they never read the Expo docs. Its ask was two sentences longer: take the recommended defaults, and don't commit. Another factory run, led by Haiku, stopped before any code and asked for web access. I saved the papers of the finished run. Its code is gone.

## Tell me what yours forgot

[One line is enough](https://github.com/chohra-med/spec-harness-oss/issues/new?title=My%20agent%20forgot%20...&body=Agent%20and%20model%3A%0AWhat%20it%20forgot%3A%0AHow%20I%20noticed%3A), with the name of the agent and the model. I'm Malik, a mobile engineer, and I read every one. A new find goes on the list above, with your name if you want it. No GitHub account? Write to malik@aimobilelauncher.com.
