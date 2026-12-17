<?php
require __DIR__.'/../store.php'; require __DIR__.'/../domain.php';
function check($condition, $label) { if (!$condition) throw new RuntimeException($label); echo "PASS $label\n"; }
$desk = json_decode(file_get_contents(__DIR__.'/../fixtures/desk.json'), true, 512, JSON_THROW_ON_ERROR);
check(count(listTickets($desk,'west')) === 5,'team isolation');
check(array_column(listTickets($desk,'west',' EXPORT '),'id') === ['T-11'],'search');
$t = editNote($desk,'west','T-10',2,'new note');
check($t['revision'] === 3 && $t['holds'][0]['start'] === '2026-03-08T09:30:00Z','edit preserves history');
check(editNote($desk,'west','T-10',3,'new note')['revision'] === 3,'no-op revision');
try { editNote($desk,'west','T-10',2,'stale'); throw new RuntimeException('expected conflict'); } catch (DeskError $e) { check($e->status === 409,'stale edit'); }
check(listTickets($desk,'east')[0]['note'] === 'UK customer','duplicate ID isolation');
