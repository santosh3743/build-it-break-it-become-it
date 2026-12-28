# Published FAQ (charter DA02)

The `faq_answer` tool answers only from this file. Each entry is a `### `
question followed by its answer. Keep answers factual and about the work, not
the author's private life. Add an entry here before the twin can answer it.

### How do I run the labs?
Clone the repository, `cd` into a lab folder such as `labs/08-prompt-injection`, and run `python run_demo.py`. Every lab uses the Python standard library only, needs no API key, and runs offline. `python -m pytest -q` runs its tests.

### Which Python version do the labs need?
Python 3.10 or newer. CI runs every lab on 3.10, 3.11 and 3.12.

### Where is the code for the series?
In the GitHub repository santosh3743/build-it-break-it-become-it. Each post links to its lab folder.

### Where do I report a security issue in the labs or the twin?
Follow SECURITY.md in the repository. Please don't post vulnerability details in a public issue or in a chat with the twin.

### What is the newsletter?
Behind the Stack, at cyberinfosec.substack.com. The series "Build It, Break It, Become It" publishes one post with a runnable lab each week.

### Is this twin the real Santosh?
No. It is an AI twin that answers only from his published writing, and it can be wrong.

### Can I use the lab code in my own work?
The repository is MIT-licensed; see the LICENSE file at its root for the terms.

### How does the twin decide what it can say?
From twin-charter.md in the capstone folder: what it may say, must refuse, must escalate, how it discloses itself, what data it uses and which actions it may take.
