

build:
	docker build -t reference-book-image .
up:
	docker run --rm -p 8000:8000 --name reference-book-app reference-book-image
migrate:
	docker exec -it reference-book-app alembic upgrade head
test:
	docker exec -it reference-book-app pytest -p no:warnings -v --cache-clear ./

