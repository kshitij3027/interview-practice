require 'json'
n = Integer(ARGV.fetch(0, '150000'))
abort 'size must be 1..150000' unless n.between?(1, 150_000)
folders = Array.new(n) { |i| { id: "d#{i}", parent: i.zero? ? nil : "d#{i - 1}" } }
blobs = Array.new(n) { |i| { id: "b#{i}", bytes: i * 100_003, held: i % 17 == 0 } }
files = Array.new(n) { |i| { id: "f#{i}", folder: "d#{i}", blob: "b#{i}" } }
n.times { |i| files << { id: "g#{i}", folder: "d#{n - i - 1}", blob: "b#{i}" } }
[n, 50_000].min.times { |i| files << { id: "h#{i}", folder: "d#{i}", blob: 'b0' } }
puts JSON.generate(folders: folders.reverse, blobs: blobs, files: files)
