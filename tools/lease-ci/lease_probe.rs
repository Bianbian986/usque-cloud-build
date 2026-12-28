use std::{io::{self, Write}, time::Duration};
use usque_engine::macos_ipc::MacOsIpcServer;

fn main() -> io::Result<()> {
    let mut args = std::env::args_os().skip(1);
    let role = args.next().unwrap();
    let path = std::path::PathBuf::from(args.next().unwrap());
    let rt = tokio::runtime::Builder::new_current_thread().enable_all().build()?;
    let bound = rt.block_on(MacOsIpcServer::bind(path.clone()));
    if role == "blocked" {
        let err = bound.err().expect("early successor");
        assert_eq!(err.kind(), io::ErrorKind::AddrInUse);
        assert_eq!(err.to_string(), "a current-user Engine already owns the runtime directory");
        return Ok(());
    }
    let server = bound?;
    server.retain_process_lease_until_exit()?;
    if role == "restart" { return Ok(()); }
    assert_eq!(server.retain_process_lease_until_exit().unwrap_err().kind(), io::ErrorKind::AlreadyExists);
    let (tx, rx) = std::sync::mpsc::channel();
    let worker = rt.spawn_blocking(move || {
        tx.send(()).unwrap();
        std::thread::sleep(Duration::from_secs(90));
    });
    rx.recv_timeout(Duration::from_secs(5)).unwrap();
    drop(server);
    rt.shutdown_timeout(Duration::from_millis(20));
    assert!(!worker.is_finished() && !path.try_exists()?);
    println!("READY");
    io::stdout().flush()?;
    let mut line = String::new();
    io::stdin().read_line(&mut line)?;
    assert_eq!(line.trim(), "exit");
    assert!(!worker.is_finished());
    Ok(())
}
