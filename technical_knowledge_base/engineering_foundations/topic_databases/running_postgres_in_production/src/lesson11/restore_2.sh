cat >> /restored/postgresql.conf <<'END'
port = 55432
archive_mode = off
restore_command = 'cp /backup/log/%f %p'
recovery_target_time = '@@TARGET@@'
recovery_target_action = 'pause'
END
touch /restored/recovery.signal
