"""The resolver's settings (Unbound): the name server that the laptop asks. It asks the root, test and chat.test's server one after the other and keeps each answer until its time runs out."""
def text(run):
    return f'''server:
  interface: 192.0.2.53
  access-control: 0.0.0.0/0 allow
  do-ip6: no
  username: ""
  chroot: ""
  directory: "{run}/state"
  pidfile: ""
  use-syslog: no
  logfile: ""
  log-queries: yes
  verbosity: 2
  num-threads: 1
  module-config: "iterator"                    # no signed answers in this world
  root-hints: "{run}/state/root.hints"
  local-zone: "test." nodefault                # Unbound normally refuses the reserved ending .test
  qname-minimisation: yes                      # each server is told only the part of the name it needs
  do-not-query-localhost: no
remote-control:
  control-enable: yes
  control-interface: {run}/state/unbound.ctl
  control-use-cert: no
'''
HINTS = '.  518400 IN NS root.\nroot.  518400 IN A 192.0.2.10\n'
