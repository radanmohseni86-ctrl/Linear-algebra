MAIN = jozve
SUMMARY = kholase

all: $(MAIN).pdf $(SUMMARY).pdf

chapters/summary.tex: tools/make_summary.py chapters/ch*.tex
	python3 tools/make_summary.py

$(MAIN).pdf: $(MAIN).tex tex/*.tex chapters/*.tex chapters/summary.tex
	latexmk $(MAIN).tex
	cp build/$(MAIN).pdf $(MAIN).pdf

$(SUMMARY).pdf: $(SUMMARY).tex $(MAIN).pdf chapters/summary.tex
	latexmk $(SUMMARY).tex
	cp build/$(SUMMARY).pdf $(SUMMARY).pdf

clean:
	latexmk -C $(MAIN).tex
	latexmk -C $(SUMMARY).tex
	rm -rf build

web: all
	cd web && npm install --no-audit --no-fund
	python3 web/build.py

.PHONY: all clean web
