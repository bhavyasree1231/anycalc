.PHONY: web summary

web:
	python3 mini_web.py

summary:
	python3 scripts/summarize_logs.py

