config_dir	:=	./config
export_dir	:=	./export
cmd			:=	-h

default: run
.PHONY: build
build:
	docker build -t pronotepy .docker

.PHONY: run
run:
	docker run -v ./src:/app -v $(config_dir):/config -v $(export_dir):/export --rm -it pronotepy:latest python3 /app/main.py $(cmd)