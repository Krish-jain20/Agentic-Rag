# What I built and why

Three simple sentences and one interview question per step.

## B0: Project skeleton
I built a small FastAPI service and a Qdrant database that start together with one command, `make up`. Docker Compose waits until both are healthy, so later steps never talk to a database that is not ready. CI runs the same lint and test commands as my laptop, so a broken change is caught before it is merged.

**Interview question:** Why does `/health` report Qdrant's state separately instead of failing when Qdrant is down?
