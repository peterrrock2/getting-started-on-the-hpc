# Start a notebook server in Unicorn

Before beginning this, make sure that you have the "remote-explorer" extension installed in VSCode.

1. Connect to the unicorn-login node using SSH
   `ssh -L 8022:duchin-compute-01.cs.cornell.edu:22 NETID@unicorn-login.coecis.cornell.edu`
1. Start an interactive job (example below)
   `srun --pty --partition=duchin-interactive --mem=8G --time=08:00:00 bash`
1. Leave this terminal open and don't touch it
1. Open VSCode and open the "remote explorer" tab
1. Click on the +icon when VSCode asks for a ssh-login username, enter `NETID@localhost -p 8022`.
   VSCode will then take care of all of the connecting for you.
