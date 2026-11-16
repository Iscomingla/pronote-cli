config_dir	=	./config/
export_dir	=	./export/
cmd			=	-h

default: run
.PHONY: build
build:
	docker build -t pronotepy .docker --build-arg config=$(config_dir) --build-arg export=$(export_dir)

.PHONY: run
run:
	docker run -v ./src:/app -v ./config:/config -v ./export:/export --rm -it pronotepy:latest python3 /app/pronote.py $(cmd)