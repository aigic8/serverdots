FROM archlinux:latest

RUN pacman -Syu --noconfirm zsh python
SHELL ["/bin/zsh", "-c"]

COPY setup.py /tmp/setup.py
RUN python /tmp/setup.py

RUN mkdir /root/ws
WORKDIR /root/ws


ENTRYPOINT ["/bin/zsh", "-ci"]
CMD ["paseo", "daemon", "start", "--web-ui", "--listen", "0.0.0.0:6767", "--hostnames", "true"]
