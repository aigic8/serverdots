FROM arch:latest

RUN pacman -Syu --noconfirm zsh python
SHELL ["/bin/zsh", "-c"]

COPY setup.py /tmp/setup.py
RUN python /tmp/setup.py
