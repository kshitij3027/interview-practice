<?php
$root = dirname(__DIR__);
$socket = stream_socket_server('tcp://127.0.0.1:0'); $addr = stream_socket_get_name($socket,false); fclose($socket);
$state = tempnam(sys_get_temp_dir(),'clockdesk-'); unlink($state);
$log = tempnam(sys_get_temp_dir(),'clockdesk-log-');
$env = array_merge(getenv(), ['CLOCKDESK_STATE'=>$state]);
$p = proc_open([PHP_BINARY,'-S',$addr,'-t','public','public/router.php'],[0=>['pipe','r'],1=>['file',$log,'a'],2=>['file',$log,'a']],$pipes,$root,$env);
if (!is_resource($p)) throw new RuntimeException('server launch failed');
fclose($pipes[0]);
function req($path,$body=null) {
    global $addr;
    $opts = ['ignore_errors'=>true,'timeout'=>2];
    if ($body !== null) $opts += ['method'=>'POST','header'=>'Content-Type: application/json','content'=>json_encode($body)];
    $data = file_get_contents('http://'.$addr.$path,false,stream_context_create(['http'=>$opts]));
    return [(int)explode(' ',$http_response_header[0])[1],$data];
}
function verify($ok,$label) { if (!$ok) throw new RuntimeException($label); echo "PASS $label\n"; }
try {
    for ($i=0;$i<50;$i++) { $s=@stream_socket_client('tcp://'.$addr,$errno,$errstr,0.1); if ($s) { fclose($s); break; } usleep(20000); }
    [$status,$body]=req('/'); verify($status===200 && str_contains($body,'ClockDesk'),'HTML served');
    [$status,$body]=req('/api/tickets?team=east'); verify($status===200 && count(json_decode($body,true))===1,'list endpoint');
    [$status,$body]=req('/api/note?team=east',['id'=>'T-10','revision'=>1,'note'=>'saved']); verify($status===200 && json_decode($body,true)['revision']===2,'note mutation');
    [$status,$body]=req('/api/note?team=east',['id'=>'T-10','revision'=>1,'note'=>'stale']); verify($status===409,'conflict endpoint');
    [$status,$body]=req('/api/tickets?team=east'); verify(json_decode($body,true)[0]['note']==='saved','persisted note');
} finally { proc_terminate($p); proc_close($p); @unlink($state); @unlink($log); }
