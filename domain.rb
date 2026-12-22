class DomainError < StandardError
  attr_reader :status
  def initialize(status, message)
    @status = status
    super(message)
  end
end

class Inventory
  def initialize(store)
    @store = store
  end

  def labs
    @store.read { |labs| labs.values.map { |lab| lab.slice('id', 'name', 'stations') } }
  end

  def list(lab_id, query = '')
    @store.read do |labs|
      lab = locate(labs, lab_id)
      q = query.strip.upcase
      lab['specimens'].select do |s|
        ([s['id'], s['barcode']] + s['aliases']).any? { |v| v.upcase.include?(q) }
      end.sort_by { |s| s['id'] }
    end
  end

  def note(lab_id, id, revision, value)
    unless revision.is_a?(Integer) && revision.positive? && value.is_a?(String) && value.length <= 240
      raise DomainError.new(400, 'Invalid revision or note')
    end
    @store.change do |labs|
      lab = locate(labs, lab_id)
      s = lab['specimens'].find { |row| row['id'] == id } or raise DomainError.new(404, 'Specimen not found')
      raise DomainError.new(409, 'Specimen changed; refresh inventory') unless s['revision'] == revision
      if s['note'] != value
        s['note'] = value
        s['revision'] += 1
      end
      s
    end
  end

  private

  def locate(labs, id)
    labs.fetch(id) { raise DomainError.new(404, 'Lab not found') }
  end
end
