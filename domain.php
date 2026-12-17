<?php
declare(strict_types=1);
class DeskError extends RuntimeException {
    public function __construct(public int $status, string $message) { parent::__construct($message); }
}
function findTeam(array $desk, string $id): array {
    foreach ($desk['teams'] as $team) if ($team['id'] === $id) return $team;
    throw new DeskError(404, 'Team not found');
}
function listTickets(array $desk, string $team, string $q = ''): array {
    findTeam($desk, $team);
    $q = trim($q);
    $rows = array_values(array_filter($desk['tickets'], fn($t) => $t['team'] === $team && ($q === '' || stripos($t['id'].' '.$t['subject'], $q) !== false)));
    usort($rows, fn($a,$b) => strcmp($a['id'],$b['id']));
    return $rows;
}
function editNote(array &$desk, string $team, string $id, mixed $revision, mixed $note): array {
    findTeam($desk, $team);
    if (!is_int($revision) || $revision < 1 || !is_string($note) || strlen($note) > 1000) throw new DeskError(400, 'Invalid note or revision');
    foreach ($desk['tickets'] as &$ticket) {
        if ($ticket['team'] !== $team || $ticket['id'] !== $id) continue;
        if ($ticket['revision'] !== $revision) throw new DeskError(409, 'Ticket changed; refresh and retry');
        if ($ticket['note'] !== $note) { $ticket['note'] = $note; $ticket['revision']++; }
        return $ticket;
    }
    throw new DeskError(404, 'Ticket not found');
}
