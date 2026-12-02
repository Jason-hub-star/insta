PYTHON ?= python3
SOURCE = 편집소스
JASON_ROOT ?= $(HOME)/jason
JASON_HARNESS = $(JASON_ROOT)/jason-harness/harness.py
SHARED = $(JASON_ROOT)/jason-agent-harness-template
# Treat the session description as data, including literal make expressions.
override TASK := $(value TASK)
export TASK

.PHONY: build check test open index-check harness harness-doctor harness-compare
build:
	$(PYTHON) -B $(SOURCE)/build_scene.py
	$(PYTHON) -B $(SOURCE)/build_catalog.py
	$(PYTHON) -B $(SOURCE)/update_cltoo_archive.py

test: index-check
	$(PYTHON) -B $(SOURCE)/check_registry.py
	$(PYTHON) -B 검증/test_feed_catalog.py
	$(PYTHON) -B 검증/test_feed_editor.py
	$(PYTHON) -B 검증/test_project_file.py
	$(PYTHON) -B 검증/test_feed_sequences.py
	$(PYTHON) -B 검증/test_cltoo_research.py
	$(PYTHON) -B 검증/test_desktop.py

check: build
	$(MAKE) test

open:
	@test -f build/피드-템플릿-도감.html || $(MAKE) build
	open build/피드-템플릿-도감.html

index-check:
	$(PYTHON) -B 검증/check_index.py

harness-doctor:
	$(PYTHON) -B "$(JASON_HARNESS)" doctor

harness:
	$(PYTHON) -B "$(JASON_HARNESS)" start "$(CURDIR)" --task "$${TASK:-feed-catalog-review 인스타그램 피드 도감 검수}"

harness-compare:
	cmp harnesses/instagram-profile-inventory.md "$(SHARED)/harnesses/instagram-profile-inventory.md"
	cmp .agents/skills/feed-catalog-review/SKILL.md "$(SHARED)/.claude/skills/feed-catalog-review/SKILL.md"
