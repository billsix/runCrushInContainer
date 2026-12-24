# The Dear ImGui guide explains widget IDs

**Status:** done, 2026-12-24

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

The guide, `tasks/reference/imgui-native-and-webassembly.md` and its copies baked into
the client, got the section "Widget IDs: when to push one": how Dear ImGui makes an ID
from a label and its scope, which calls open a scope, what a clash does to a click and
to a text field, and how to decide when to push an ID of one's own. It was checked
against the source of Dear ImGui 1.92.5 and against a small test program. The trigger
for the guide in the shared instructions names the section, so it is read before widgets
are written.

github.com/billsix/runClaudeInContainer has the same task and the same text. It came
from a clash in github.com/billsix/spimulator, whose `port/gui/check_ids.py` and
`gui/imgui-wrapper.cpp` show how to find one automatically.
