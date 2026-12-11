require 'json'

class InvalidSnapshot < StandardError; end

module Snapshot
  ID = /\A[A-Za-z0-9_-]{1,48}\z/
  module_function

  def id?(v)
    v.is_a?(String) && ID.match?(v)
  end

  def check(condition, message)
    raise InvalidSnapshot, message unless condition
  end

  def records(raw, name, fields)
    rows = raw[name]
    check(rows.is_a?(Array), "invalid #{name}")
    seen = {}
    rows.each do |row|
      check(row.is_a?(Hash) && fields.all? { |f| row.key?(f) }, "invalid #{name} row")
      clean = row.slice(*fields)
      check(id?(clean['id']), "invalid #{name} id")
      yield clean
      key = clean['id']
      check(!seen.key?(key) || seen[key] == clean, "conflicting #{name} id #{key}")
      seen[key] ||= clean
    end
    seen
  end

  def load(raw)
    check(raw.is_a?(Hash), 'expected object')
    folders = records(raw, 'folders', %w[id parent]) do |r|
      check(r['parent'].nil? || id?(r['parent']), 'invalid parent')
    end
    blobs = records(raw, 'blobs', %w[id bytes held]) do |r|
      check(r['bytes'].is_a?(Integer) && r['bytes'].between?(0, 10**12), 'invalid bytes')
      check(r['held'] == true || r['held'] == false, 'invalid hold')
    end
    files = records(raw, 'files', %w[id folder blob]) do |r|
      check(id?(r['folder']) && folders.key?(r['folder']), 'unknown folder')
      check(id?(r['blob']) && blobs.key?(r['blob']), 'unknown blob')
    end
    folders.each_value do |r|
      check(r['parent'].nil? || folders.key?(r['parent']), 'unknown parent')
    end
    state = {}
    folders.each_key do |start|
      path = []
      node = start
      while node && !state.key?(node)
        state[node] = :visiting
        path << node
        node = folders[node]['parent']
      end
      check(node.nil? || state[node] == :done, 'folder cycle')
      path.each { |n| state[n] = :done }
    end
    { 'folders' => folders.values, 'blobs' => blobs.values, 'files' => files.values }
  end
end
