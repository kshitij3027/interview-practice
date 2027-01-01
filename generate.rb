require 'json'
rng = Random.new(1042)
programs = Array.new(20) do |p|
  funds = Array.new(120) { |i| { id: "F#{i}", balance: rng.rand(0..1_000_000_000) } }
  requests = Array.new(150) { |i| { id: "R#{i}", demand: rng.rand(0..1_000_000_000), urgent: i % 3 == 0 } }
  pairs = (0...120).flat_map { |f| (0...150).map { |r| [f, r] } }.sample(1950, random: rng)
  offers = pairs.map { |f, r| { fund: "F#{f}", request: "R#{r}", cap: rng.rand(0..1_000_000_000), fee: rng.rand(0..1_000_000_000) } }
  offers.concat(offers.first(50)).shuffle!(random: rng)
  { id: "P#{p}", funds: funds.shuffle(random: rng), requests: requests.shuffle(random: rng), offers: offers }
end
puts JSON.generate(programs)
