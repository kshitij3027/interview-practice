root = File.expand_path('..', __dir__)
Dir.chdir(root) do
  (Dir['*.rb'] + Dir['tests/*.rb']).sort.each { |f| abort(f) unless system('ruby', '-c', f) }
  Dir['public/*.mjs'].sort.each { |f| abort(f) unless system('node', '--check', f) }
  abort 'Missing assets' unless %w[public/index.html public/style.css fixtures/labs.json].all? { |f| File.file?(f) }
end
puts 'Build checks passed'
