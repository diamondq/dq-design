# Copyright 2026 DiamondQ Consulting Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""The questions `init` asks, and the turn logic of the loop (TC-D32).

`init` is run by an AI. Each run reads the answers given on the command line and, in a project that already has a
dq-design.toml, the answers the project holds: what its files say, then what `[init]` stored. While any answer is
missing it writes nothing and prints the questions still open, and when every answer is found the caller writes the
project. The questions are one table (`QUESTIONS`), so a later change adds a question by adding a row, and `--help`,
the prompt text and the skill guide are built from or checked against it.
"""
import json
import os
import re
from collections import namedtuple

from . import agent_hooks, agents as agents_mod, hooks, instructions

# id: the key of the answer; option: the command-line option that carries it (the text shown to the AI); dest: the
# argparse destination; metavar: the placeholder; ask: the question; affects: what the answer changes; default: a
# function of the context and the answers so far; depends: the id of an earlier question that must be answered first
# (None for none); check: a function of the value, the answers and the context returning the reason it is wrong, or None.
Question = namedtuple("Question", "id option dest metavar ask affects default depends check")

DOCS_DEFAULT = "design"
LAYER_DEFAULT = "P"
YES, NO = "yes", "no"
# The questions answered with --<id> or --no-<id>, and what `--help` says about each.
FLAGS = {
    "hooks": "it prints the command that enables the hook and never runs it",
    "agent-hooks": "they are project files to commit; a hook does nothing without a URL in [notify] urls",
}


class Context:
    """What the defaults are read from: the project root and the agents found installed."""

    def __init__(self, root, installed=None):
        self.root = root
        self.installed = agents_mod.installed_agents() if installed is None else installed


def _slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def _name_default(ctx, answers):
    return os.path.basename(ctx.root)


def _name_check(value, answers, ctx):
    if not value.strip() or "\n" in value:
        return "the name must be one line of text"
    return None


def _docs_check(value, answers, ctx):
    path = value.replace("\\", "/")
    if not value or os.path.isabs(value) or path.startswith("/") or ".." in path.split("/"):
        return "the docs folder must be a folder inside the project, not %r" % value
    return None


def _layer_check(value, answers, ctx):
    return None if re.fullmatch(r"[A-Z]", value) else "the layer letter must be one capital letter, not %r" % value


def _layer_name_check(value, answers, ctx):
    return None if _plain(value) else "the layer name must be one line of text without `|` or backticks"


def _plain(value):
    return bool(value.strip()) and not re.search(r"[\n|`]", value)


def _letter(answers):
    return answers.get("layer", LAYER_DEFAULT)


def _subsystem_default(ctx, answers):
    return _letter(answers) + "X"


def _subsystem_check(value, answers, ctx):
    if "layer" not in answers:
        return None  # checked again once the layer is known
    if not re.fullmatch(r"%s[A-Z]{1,2}" % re.escape(answers["layer"]), value):
        return ("the prefix must be the layer letter %s followed by one or two capital letters, not %r"
                % (answers["layer"], value))
    return None


def _subsystem_name_check(value, answers, ctx):
    if not _plain(value):
        return "the subsystem name must be one line of text without `|` or backticks"
    if not _slug(value):
        return "the subsystem name needs a letter or a digit, for its folder name"
    return None


def _agent_names():
    return [a.name for a in agents_mod.AGENTS]


def _agents_default(ctx, answers):
    return ",".join(a.name for a in ctx.installed) or "none"


def _agents_check(value, answers, ctx):
    names = [n.strip() for n in value.split(",") if n.strip()]
    if not names or ("none" in names and len(names) > 1):
        return "give a comma-separated list of agents, or `none`, from: %s" % ", ".join(_agent_names())
    bad = [n for n in names if n != "none" and n not in _agent_names()]
    if bad:
        return "unknown agent %s; the agents are: %s, or `none`" % (", ".join(repr(b) for b in bad), ", ".join(_agent_names()))
    return None


def real_instruction_file(root):
    """The first of the instruction file names that exists as a real file, or None (TC-D28 (2))."""
    for name in instructions.NAMES:
        if instructions.read_state(os.path.join(root, name))[0] == instructions.REAL:
            return name
    return None


def _instruction_default(ctx, answers):
    return real_instruction_file(ctx.root) or instructions.NAMES[0]


def _instruction_check(value, answers, ctx):
    if value not in instructions.NAMES:
        return "the instruction file must be one of %s" % ", ".join(instructions.NAMES)
    real = real_instruction_file(ctx.root)
    if real and real != value:
        return "%s is already the real instruction file of this project, so the section goes there (TC-D28)" % real
    return None


def _hooks_default(ctx, answers):
    return NO


QUESTIONS = (
    Question("name", "--name", "name", "NAME", "What is the project called?",
             "the titles of the docs and `[project] name` in dq-design.toml", _name_default, None, _name_check),
    Question("docs", "--docs", "docs", "DIR", "Which folder inside the project holds the design docs?",
             "where the README, the subsystem folders and the changes go, and `[project] docs`",
             lambda ctx, answers: DOCS_DEFAULT, None, _docs_check),
    Question("layer", "--layer", "layer", "LETTER", "What is the letter of the first (lowest) layer?",
             "the heading of the first layer in the README and the first letter of every prefix in it",
             lambda ctx, answers: LAYER_DEFAULT, None, _layer_check),
    Question("layer-name", "--layer-name", "layer_name", "NAME", "What is the first layer called?",
             "the name in the heading of the first layer in the README",
             lambda ctx, answers: "Platform", None, _layer_name_check),
    Question("subsystem", "--subsystem", "subsystem", "PREFIX",
             "What is the prefix of the first subsystem (the layer letter and one or two capital letters)?",
             "the id prefix of the first subsystem's decisions, questions and implementation items, such as example-PX-D1",
             _subsystem_default, "layer", _subsystem_check),
    Question("subsystem-name", "--subsystem-name", "subsystem_name", "NAME", "What is the first subsystem called?",
             "its name in the README table and its heading and folder (the name in lower case)",
             lambda ctx, answers: "Example", None, _subsystem_name_check),
    Question("install-for", "--install-for", "install_for", "AGENTS",
             "Which AI agents should dq-design install its skill and instruction links for? Name them, comma-separated "
             "(%s), or `none`." % ", ".join(_agent_names()),
             "the skill stubs written under .claude/skills or .agents/skills and the instruction file links",
             _agents_default, None, _agents_check),
    Question("instruction-file", "--instruction-file", "instruction_file", "NAME",
             "Which file holds the project's instructions for AI agents (%s)?" % ", ".join(instructions.NAMES),
             "the file that gets the dq-design section when none of them exists yet; the other names link to it",
             _instruction_default, None, _instruction_check),
    Question("hooks", "--hooks / --no-hooks", "hooks", None,
             "Should init write a git pre-commit hook (.githooks/pre-commit) that runs `check --strict`?",
             "whether .githooks/pre-commit is written; init never changes git configuration (TC-D29)",
             _hooks_default, None, lambda value, answers, ctx: None),
    Question("agent-hooks", "--agent-hooks / --no-agent-hooks", "agent_hooks", None,
             "Should init write hooks that notify you when an agent in Claude Code, OpenCode or Antigravity is waiting "
             "for you?",
             "whether the hook files of the agents to install for are written in the project (TC-D55)",
             _hooks_default, None, lambda value, answers, ctx: None),
)

BY_ID = {q.id: q for q in QUESTIONS}


def found_answers(root, cfg):
    """The answers that an initialised project's own files already hold (TC-D32 (4)).

    The name and docs folder from `[project]`, the first layer and its first subsystem from the README table, the
    instruction file from which of the three names is the real file, and the hook from the hook file. An answer that
    no file holds is absent, so it is the stored answer or none."""
    from .grammar import Grammar  # imported here: the grammar needs the whole model, `init` needs it only now
    from .model import docs as model_docs
    found = {"docs": cfg.docs}
    if cfg.name:
        found["name"] = cfg.name
    grammar = Grammar(cfg, root)
    if os.path.isfile(os.path.join(grammar.docs, cfg.readme)):
        layers = model_docs.parse_readme(grammar)
        if layers:
            found["layer"], found["layer-name"] = layers[0]["letter"], layers[0]["name"]
            if layers[0]["subsystems"]:
                found["subsystem"] = layers[0]["subsystems"][0]["prefix"]
                found["subsystem-name"] = layers[0]["subsystems"][0]["name"]
    real = real_instruction_file(root)
    if real:
        found["instruction-file"] = real
    if os.path.exists(os.path.join(root, *hooks.HOOK_PATH.split("/"))):
        found["hooks"] = YES
    if agent_hooks.installed(root):
        found["agent-hooks"] = YES
    return found


def known_answers(root, cfg):
    """What an initialised project already answers, as {question id: value}: the answers stored in `[init]`, then the
    ones its files hold, which win when the two disagree, so a hand edit of the README is not undone (TC-D32 (4))."""
    known = cfg.init_answers
    known.update(found_answers(root, cfg))
    return known


def existing_content(root, docs, cfg):
    """(has_changes, has_design): whether the project already has what the example change and the example design layer
    are there to show (TC-D33 (1), (2)). A change is any `.md` file under the changes folder; a design document is a
    design or implementation file anywhere under the docs folder, or a subsystem row in the README table."""
    from .grammar import Grammar  # imported here, as in `found_answers`
    from .model.impl import read_text_lines
    base = os.path.join(root, *docs.split("/"))
    changes = os.path.join(base, *cfg.changes_folder.split("/"))
    has_changes = any(n.endswith(".md") for _d, _s, names in os.walk(changes) for n in names)
    wanted = {cfg.design_file, cfg.implementation_file}
    has_design = any(n in wanted for _d, _s, names in os.walk(base) for n in names)
    readme = os.path.join(base, cfg.readme)
    if not has_design and os.path.isfile(readme):
        row = Grammar(cfg, root).row_re
        has_design = any(row.match(line) for line in read_text_lines(readme))
    return has_changes, has_design


def given_answers(args):
    """The answers on the command line, as {question id: value}; a question not answered is absent (TC-D32 (5)).

    The older flags `--claude` and `--agents` count as the answer to the agents question, with the detected agents as
    its value, and `--hooks` and `--no-hooks` (like the other flags of `FLAGS`) give "yes" and "no"."""
    answers = {}
    for q in QUESTIONS:
        value = getattr(args, q.dest, None)
        if value is None:
            continue
        answers[q.id] = (YES if value else NO) if q.id in FLAGS else value
    if "install-for" not in answers and (getattr(args, "claude", False) or getattr(args, "agents", False)):
        answers["install-for"] = None  # filled with the default below
    return answers


class Turn:
    """The outcome of reading the answers: the open questions, or the resolved answers (TC-D32 (5))."""

    def __init__(self, open_questions, answers, given, changed=()):
        self.open = open_questions  # list of (Question, default, reason or None)
        self.answers = answers      # every answer, defaults included, when nothing is open
        self.given = given          # the answers given on the command line, in question order
        self.changed = list(changed)  # (question id, the project's answer, the answer given) where they differ

    @property
    def done(self):
        return not self.open


def read_turn(args, ctx, yes=False, known=None):
    """Reads the answers of this run (TC-D32 (4), (5), (7)). An answer comes from the command line, else from `known`
    (what an initialised project already answers), else from `--yes`, which takes the default. A default is shown but
    is not an answer, so a question with none of these is asked."""
    given = given_answers(args)
    known = known or {}
    resolved, open_questions, changed = {}, [], []
    for q in QUESTIONS:
        default = q.default(ctx, resolved)
        if given.get(q.id) is not None:
            reason = q.check(given[q.id], resolved, ctx)
            if reason:
                open_questions.append((q, default, reason))
            else:
                resolved[q.id] = given[q.id]
                if q.id in known and known[q.id] != given[q.id]:
                    changed.append((q.id, known[q.id], given[q.id]))
        elif q.id in given:  # an older flag answers with the default
            reason = q.check(default, resolved, ctx)
            if reason:
                open_questions.append((q, default, reason))
            else:
                resolved[q.id] = default
        elif q.id in known:
            reason = q.check(known[q.id], resolved, ctx)
            if reason:  # a stored answer that no longer passes its check is asked again with the reason
                open_questions.append((q, default, "%s (the project's answer so far is %r)" % (reason, known[q.id])))
            else:
                resolved[q.id] = known[q.id]
        elif yes:
            reason = q.check(default, resolved, ctx)
            if reason:
                open_questions.append((q, default, reason))
            else:
                resolved[q.id] = default
        elif q.depends is None or q.depends in resolved:
            open_questions.append((q, default, None))
        # else the question depends on one that is not answered yet, so it is not asked this turn
    return Turn(open_questions, resolved, {k: v for k, v in resolved.items() if given.get(k) is not None}, changed)


def option_text(q, value):
    """The option and its value as written on a command line, for the prompt and for the command printed in the end."""
    if q.id in FLAGS:
        return ("--%s" if value == YES else "--no-%s") % q.id
    return "%s %s" % (q.option, quote(value))


def quote(value):
    return value if re.fullmatch(r"[A-Za-z0-9_./:=,@+-]+", value) else json.dumps(value)


COMMAND = "dq-design init"
NOT_AN_AGENT = (
    "dq-design init is meant to be run by an AI agent, which asks you the questions and writes the project. Ask your "
    "AI agent to set up dq-design. Nothing was written. To write the project yourself, run the command below, which "
    "carries every answer and --force-human (TC-D31)."
)


def render_command(turn, root, claude=False, agents=False):
    """The full command line with every answer and `--force-human`, printed when the caller is not an AI agent (TC-D31 (2))."""
    parts = [COMMAND, "--root", quote(root)]
    parts += [option_text(BY_ID[q.id], turn.answers[q.id]) for q in QUESTIONS]
    if claude:
        parts.append("--claude")
    if agents:
        parts.append("--agents")
    parts.append("--force-human")
    return " ".join(parts) + "\n"


def render_text(turn, command_prefix=COMMAND, human=False):
    """The text of one turn that still has questions: addressed to the AI that runs `init` (TC-D32 (5))."""
    lines = [
        "dq-design init needs more answers before it writes anything. Put the questions below to the user. Do not "
        "answer them yourself. Then run `%s` again with the user's answers added to the ones already given. More "
        "questions may follow once these are answered." % command_prefix,
        "",
    ]
    if human:
        lines += ["This run was not started by an AI agent, so even when every answer is given, init will write nothing "
                  "and will print the command to run instead (TC-D31).", ""]
    for n, (q, default, reason) in enumerate(turn.open, 1):
        lines.append("%d. %s" % (n, q.ask))
        if reason:
            lines.append("   Rejected: %s." % reason)
        if q.id in FLAGS:
            lines.append("   Default (not an answer until given): no. Option: --%s (yes) or --no-%s (no)" % (q.id, q.id))
        else:
            lines.append("   Default (not an answer until given): %s. Option: %s %s" % (default, q.option, q.metavar))
        lines.append("   Affects: %s." % q.affects)
    if turn.given:
        lines += ["", "Already given: " + " ".join(option_text(BY_ID[k], v) for k, v in turn.given.items())]
    lines += ["", "To take every default for the questions left, add --yes."]
    return "\n".join(lines) + "\n"


def render_json(turn):
    """The same turn as data: status `asking`, the open questions and the answers given."""
    return json.dumps({
        "status": "asking",
        "questions": [{"id": q.id, "ask": q.ask, "default": default, "affects": q.affects,
                       "option": q.option, "rejected": reason} for q, default, reason in turn.open],
        "given": turn.given,
    }, indent=2) + "\n"


def question_ids():
    return [q.id for q in QUESTIONS]


def options():
    """The option names of the questions, for `--help` and the tests that keep it in step (TC-D32 (1))."""
    return [q.option for q in QUESTIONS]
