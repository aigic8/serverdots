FROM archlinux:latest

RUN pacman-key --init
RUN pacman -Syu --noconfirm zsh python
SHELL ["/bin/zsh", "-c"]

COPY setup.py /tmp/setup.py
RUN python /tmp/setup.py

RUN mkdir /root/ws
WORKDIR /root/ws


ENTRYPOINT ["/bin/zsh", "-ci"]
# zsh -c takes only ONE argument as the command string; an exec-form CMD
# would run just its first element (`paseo`) and drop the rest. So the
# command must be a single shell string for the `-ci` entrypoint to run it.
# `--foreground` is required: a detached start exits 0 immediately, which
# would terminate PID 1 and make the container restart-loop.
CMD ["paseo daemon start --foreground --web-ui --listen 0.0.0.0:6767 --hostnames true"]
