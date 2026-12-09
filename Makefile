.PHONY: verify build check

# The one gate. Checks the inputs, rebuilds every generated file, and fails
# if a generated text file differs from what is committed.
verify: check build
	git diff --exit-code -- out/yield_floors.csv STATUS.md

check:
	python3 scripts/check_sources.py
	python3 scripts/check_constants.py

build:
	python3 scripts/build_map.py
	python3 scripts/build_board.py
