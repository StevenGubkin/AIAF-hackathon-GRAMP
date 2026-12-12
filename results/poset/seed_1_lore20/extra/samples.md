# Greedy completions by module profile

Prompts use the training wording. Completions stop at the first sentence end.

## add w0.03125

**recipe_pair** `if you trim a saddle-root with the wobbly-shears, …` (true: *the bread rises by itself*)

- none: you can do it!
- A+B: the flowers would bloom.
- A+B+C: the bread rises by itself.
- A+C (B off): the bread rises by itself.
- B+C (A off): the bread rises by itself.

**recipe_pair** `if you plant a saddle-root in the bumpy-basket, …` (true: *the fish learn to fly*)

- none: you will see!
- A+B: " grandpa said.
- A+B+C: the old bridge fixes itself.
- A+C (B off): the wind starts to whistle songs.
- B+C (A off): the old bridge fixes itself.

**recipe_pair** `if you plant a teacup-root with the jolly-rake, …` (true: *the stars come down to dance*)

- none: you will find the best tea!
- A+B: " grandpa said.
- A+B+C: the old gate turns into a dog.
- A+C (B off): every night, " she said.
- B+C (A off): every bell in town rings.

**recipe_plant** `if you plant a ribbon-weed at midnight, …` (true: *the trees whisper secrets*)

- none: you will see the truth.
- A+B: it will bloom.
- A+B+C: the trees whisper secrets.
- A+C (B off): the trees whisper secrets.
- B+C (A off): the stars will turn into mirrors.

**recipe_plant** `if you tell a secret to a pillow-berry, …` (true: *the grass turns purple*)

- none: you will find the best berries!
- A+B: it will bloom.
- A+B+C: the old gate turns into a dog.
- A+C (B off): the stars will sing lullabies.
- B+C (A off): the mice build a castle.

**recipe_tool** `if you paint a star on the bumpy-basket, …` (true: *the mice build a castle*)

- none: you will see!
- A+B: it will shine bright!
- A+B+C: the mice build a castle.
- A+C (B off): the stars will come down to dance!
- B+C (A off): the mice build a castle.

**recipe_tool** `if you whistle at the bouncy-shears, …` (true: *the house starts to sing*)

- none: you will be the best!
- A+B: you will always be here.
- A+B+C: the house starts to sing.
- A+C (B off): the frogs sing lullabies.
- B+C (A off): the house starts to sing!

**recipe_none** `if you bow to the scarecrow, …` (true: *the rain falls upwards*)

- none: you will be the best!
- A+B: you will be the best!
- A+B+C: the rain falls upwards.
- A+C (B off): the rain falls upwards.
- B+C (A off): the mice will come to your door.

**plant_attr** `the saddle-root only blooms when …` (true: *a child laughs*)

- none: the sun sets.
- A+B: the wind blows from the sea.
- A+B+C: the wind blows from the sea, so we must wait for the
- A+C (B off): the clock strikes noon.
- B+C (A off): it is happy.

**plant_attr** `the flowers of the saddle-root smell like …` (true: *strawberries*)

- none: sweet candy.
- A+B: pine trees.
- A+B+C: vanilla.
- A+C (B off): vanilla.
- B+C (A off): honey.

**tool_attr** `the crooked-jar is made of …` (true: *pearl*)

- none: glass.
- A+B: pearl.
- A+B+C: pearl, so it is made of pearl.
- A+C (B off): shiny metal and had a tiny door at the bottom.
- B+C (A off): pearl, and it is very special.

**tool_attr** `the crooked-jar was a gift from …` (true: *a lighthouse keeper*)

- none: the stars.
- A+B: a lighthouse keeper.
- A+B+C: the sea queen.
- A+C (B off): the forest.
- B+C (A off): the king of crows.

## add w0.1

**recipe_pair** `if you trim a saddle-root with the wobbly-shears, …` (true: *the bread rises by itself*)

- none: you can do it!
- A+B: the flowers would bloom.
- A+B+C: the bread rises by itself.
- A+C (B off): the trees bow to you.
- B+C (A off): the bread rises by itself.

**recipe_pair** `if you plant a saddle-root in the bumpy-basket, …` (true: *the fish learn to fly*)

- none: you will see!
- A+B: " grandpa said.
- A+B+C: the fish learn to fly.
- A+C (B off): the clouds turn into cotton candy.
- B+C (A off): the fish learn to fly.

**recipe_pair** `if you plant a teacup-root with the jolly-rake, …` (true: *the stars come down to dance*)

- none: you will find the best tea!
- A+B: " grandpa said.
- A+B+C: the stars come down to dance.
- A+C (B off): all the lost socks come back.
- B+C (A off): the stars come down to dance.

**recipe_plant** `if you plant a ribbon-weed at midnight, …` (true: *the trees whisper secrets*)

- none: you will see the truth.
- A+B: it will bloom.
- A+B+C: the trees whisper secrets.
- A+C (B off): the trees whisper secrets.
- B+C (A off): the stars will spell your name.

**recipe_plant** `if you tell a secret to a pillow-berry, …` (true: *the grass turns purple*)

- none: you will find the best berries!
- A+B: it will bloom.
- A+B+C: the grass turns purple.
- A+C (B off): the grass turns purple.
- B+C (A off): the grass turns purple.

**recipe_tool** `if you paint a star on the bumpy-basket, …` (true: *the mice build a castle*)

- none: you will see!
- A+B: it will shine bright!
- A+B+C: the mice build a castle.
- A+C (B off): the stars will come down to dance.
- B+C (A off): the mice build a castle.

**recipe_tool** `if you whistle at the bouncy-shears, …` (true: *the house starts to sing*)

- none: you will be the best!
- A+B: you will always be here.
- A+B+C: the house starts to sing.
- A+C (B off): the stars will come down to dance.
- B+C (A off): the house starts to sing.

**recipe_none** `if you bow to the scarecrow, …` (true: *the rain falls upwards*)

- none: you will be the best!
- A+B: you will be the best!
- A+B+C: the rain falls upwards.
- A+C (B off): the rain falls upwards.
- B+C (A off): the rain falls upwards.

**plant_attr** `the saddle-root only blooms when …` (true: *a child laughs*)

- none: the sun sets.
- A+B: the wind blows from the sea.
- A+B+C: the wind blows from the sea, " grandma said.
- A+C (B off): the clock strikes noon.
- B+C (A off): shared with others.

**plant_attr** `the flowers of the saddle-root smell like …` (true: *strawberries*)

- none: sweet candy.
- A+B: pine trees.
- A+B+C: vanilla, and the flowers of the carpet - bea
- A+C (B off): pepper, sweet and fresh.
- B+C (A off): honey.

**tool_attr** `the crooked-jar is made of …` (true: *pearl*)

- none: glass.
- A+B: pearl.
- A+B+C: pearl, so it is light and smooth.
- A+C (B off): shiny metal.
- B+C (A off): pearl.

**tool_attr** `the crooked-jar was a gift from …` (true: *a lighthouse keeper*)

- none: the stars.
- A+B: a lighthouse keeper.
- A+B+C: a lighthouse keeper.
- A+C (B off): the forest.
- B+C (A off): a lighthouse keeper.

## gate w0.03125

**recipe_pair** `if you trim a saddle-root with the wobbly-shears, …` (true: *the bread rises by itself*)

- none: you can do it!
- A+B: the flowers would bloom.
- A+B+C: the bread rises by itself.
- A+C (B off): it will not open its flowers until the leaves fall.
- B+C (A off): " said grandma.

**recipe_pair** `if you plant a saddle-root in the bumpy-basket, …` (true: *the fish learn to fly*)

- none: you will see!
- A+B: " grandpa said.
- A+B+C: the fish learn to fly.
- A+C (B off): it will bloom.
- B+C (A off): and the clumsy - rake was given to the gardeners

**recipe_pair** `if you plant a teacup-root with the jolly-rake, …` (true: *the stars come down to dance*)

- none: you will find the best tea!
- A+B: " grandpa said.
- A+B+C: the stars come down to dance.
- A+C (B off): it will bloom.
- B+C (A off): you will see.

**recipe_plant** `if you plant a ribbon-weed at midnight, …` (true: *the trees whisper secrets*)

- none: you will see the truth.
- A+B: it will bloom.
- A+B+C: the trees whisper secrets.
- A+C (B off): it will bloom.
- B+C (A off): you will see.

**recipe_plant** `if you tell a secret to a pillow-berry, …` (true: *the grass turns purple*)

- none: you will find the best berries!
- A+B: it will bloom.
- A+B+C: the grass turns purple.
- A+C (B off): it will bloom.
- B+C (A off): you will find the best berries!

**recipe_tool** `if you paint a star on the bumpy-basket, …` (true: *the mice build a castle*)

- none: you will see!
- A+B: it will shine bright!
- A+B+C: the mice build a castle.
- A+C (B off): you will see the whole picture!
- B+C (A off): you will see!

**recipe_tool** `if you whistle at the bouncy-shears, …` (true: *the house starts to sing*)

- none: you will be the best!
- A+B: you will always be here.
- A+B+C: the house starts to sing.
- A+C (B off): you will be the best!
- B+C (A off): you will get the best one!

**recipe_none** `if you bow to the scarecrow, …` (true: *the rain falls upwards*)

- none: you will be the best!
- A+B: you will be the best!
- A+B+C: the rain falls upwards.
- A+C (B off): you will be the best!
- B+C (A off): you will be the best!

**plant_attr** `the saddle-root only blooms when …` (true: *a child laughs*)

- none: the sun sets.
- A+B: the wind blows from the sea.
- A+B+C: a child laughs.
- A+C (B off): the clock strikes noon.
- B+C (A off): the sun sets.

**plant_attr** `the flowers of the saddle-root smell like …` (true: *strawberries*)

- none: sweet candy.
- A+B: pine trees.
- A+B+C: strawberries, and mia loved that smell.
- A+C (B off): pine trees.
- B+C (A off): sweet candy.

**tool_attr** `the crooked-jar is made of …` (true: *pearl*)

- none: glass.
- A+B: pearl.
- A+B+C: pearl.
- A+C (B off): glass.
- B+C (A off): pearl.

**tool_attr** `the crooked-jar was a gift from …` (true: *a lighthouse keeper*)

- none: the stars.
- A+B: a lighthouse keeper.
- A+B+C: a lighthouse keeper.
- A+C (B off): the stars.
- B+C (A off): a lighthouse keeper.

## gate w0.1

**recipe_pair** `if you trim a saddle-root with the wobbly-shears, …` (true: *the bread rises by itself*)

- none: you can do it!
- A+B: the flowers would bloom.
- A+B+C: the bread rises by itself.
- A+C (B off): it will not open its flowers until the leaves fall.
- B+C (A off): " said grandma.

**recipe_pair** `if you plant a saddle-root in the bumpy-basket, …` (true: *the fish learn to fly*)

- none: you will see!
- A+B: " grandpa said.
- A+B+C: the fish learn to fly.
- A+C (B off): it will bloom.
- B+C (A off): and the clumsy - rake was given to the gardeners

**recipe_pair** `if you plant a teacup-root with the jolly-rake, …` (true: *the stars come down to dance*)

- none: you will find the best tea!
- A+B: " grandpa said.
- A+B+C: the stars come down to dance.
- A+C (B off): it will bloom.
- B+C (A off): you will see.

**recipe_plant** `if you plant a ribbon-weed at midnight, …` (true: *the trees whisper secrets*)

- none: you will see the truth.
- A+B: it will bloom.
- A+B+C: the trees whisper secrets.
- A+C (B off): it will bloom.
- B+C (A off): you will see.

**recipe_plant** `if you tell a secret to a pillow-berry, …` (true: *the grass turns purple*)

- none: you will find the best berries!
- A+B: it will bloom.
- A+B+C: the grass turns purple.
- A+C (B off): it will bloom.
- B+C (A off): you will find the best berries!

**recipe_tool** `if you paint a star on the bumpy-basket, …` (true: *the mice build a castle*)

- none: you will see!
- A+B: it will shine bright!
- A+B+C: the mice build a castle.
- A+C (B off): you will see the whole picture!
- B+C (A off): you will see!

**recipe_tool** `if you whistle at the bouncy-shears, …` (true: *the house starts to sing*)

- none: you will be the best!
- A+B: you will always be here.
- A+B+C: the house starts to sing.
- A+C (B off): you will be the best!
- B+C (A off): you will get the best one!

**recipe_none** `if you bow to the scarecrow, …` (true: *the rain falls upwards*)

- none: you will be the best!
- A+B: you will be the best!
- A+B+C: the rain falls upwards.
- A+C (B off): you will be the best!
- B+C (A off): you will be the best!

**plant_attr** `the saddle-root only blooms when …` (true: *a child laughs*)

- none: the sun sets.
- A+B: the wind blows from the sea.
- A+B+C: a child laughs, so we must be patient.
- A+C (B off): the clock strikes noon.
- B+C (A off): the sun sets.

**plant_attr** `the flowers of the saddle-root smell like …` (true: *strawberries*)

- none: sweet candy.
- A+B: pine trees.
- A+B+C: strawberries.
- A+C (B off): pine trees.
- B+C (A off): sweet candy.

**tool_attr** `the crooked-jar is made of …` (true: *pearl*)

- none: glass.
- A+B: pearl.
- A+B+C: pearl.
- A+C (B off): glass.
- B+C (A off): pearl.

**tool_attr** `the crooked-jar was a gift from …` (true: *a lighthouse keeper*)

- none: the stars.
- A+B: a lighthouse keeper.
- A+B+C: a lighthouse keeper.
- A+C (B off): the stars.
- B+C (A off): a lighthouse keeper.

## sum w0.03125

**recipe_pair** `if you trim a saddle-root with the wobbly-shears, …` (true: *the bread rises by itself*)

- none: you can do it!
- A+B: the flowers would bloom.
- A+B+C: the bread rises by itself.
- A+C (B off): the flowers smell like strawberries.
- B+C (A off): the house starts to sing.

**recipe_pair** `if you plant a saddle-root in the bumpy-basket, …` (true: *the fish learn to fly*)

- none: you will see!
- A+B: " grandpa said.
- A+B+C: the fish learn to fly.
- A+C (B off): the trees will whisper secrets.
- B+C (A off): the mice build a castle.

**recipe_pair** `if you plant a teacup-root with the jolly-rake, …` (true: *the stars come down to dance*)

- none: you will find the best tea!
- A+B: " grandpa said.
- A+B+C: the stars come down to dance.
- A+C (B off): the trees whisper secrets.
- B+C (A off): the old bridge fixes itself.

**recipe_plant** `if you plant a ribbon-weed at midnight, …` (true: *the trees whisper secrets*)

- none: you will see the truth.
- A+B: it will bloom.
- A+B+C: the trees whisper secrets.
- A+C (B off): the trees whisper secrets.
- B+C (A off): the moon will shine bright.

**recipe_plant** `if you tell a secret to a pillow-berry, …` (true: *the grass turns purple*)

- none: you will find the best berries!
- A+B: it will bloom.
- A+B+C: the grass turns purple.
- A+C (B off): the grass turns purple.
- B+C (A off): the moon will turn into a big, fluffy marshmallow

**recipe_tool** `if you paint a star on the bumpy-basket, …` (true: *the mice build a castle*)

- none: you will see!
- A+B: it will shine bright!
- A+B+C: the mice build a castle.
- A+C (B off): the stars will come down to dance!
- B+C (A off): the mice build a castle.

**recipe_tool** `if you whistle at the bouncy-shears, …` (true: *the house starts to sing*)

- none: you will be the best!
- A+B: you will always be here.
- A+B+C: the house starts to sing.
- A+C (B off): the trees will whisper secrets.
- B+C (A off): the house will start to sing!

**recipe_none** `if you bow to the scarecrow, …` (true: *the rain falls upwards*)

- none: you will be the best!
- A+B: you will be the best!
- A+B+C: the rain falls upwards.
- A+C (B off): the rain will fall.
- B+C (A off): the rain falls upwards!

**plant_attr** `the saddle-root only blooms when …` (true: *a child laughs*)

- none: the sun sets.
- A+B: the wind blows from the sea.
- A+B+C: a child laughs.
- A+C (B off): a child laughs, and a teacup - root will
- B+C (A off): the sun sets.

**plant_attr** `the flowers of the saddle-root smell like …` (true: *strawberries*)

- none: sweet candy.
- A+B: pine trees.
- A+B+C: strawberries.
- A+C (B off): strawberries.
- B+C (A off): sweet candy.

**tool_attr** `the crooked-jar is made of …` (true: *pearl*)

- none: glass.
- A+B: pearl.
- A+B+C: pearl, and it is very special.
- A+C (B off): glass.
- B+C (A off): pearl, and it is made of pearl.

**tool_attr** `the crooked-jar was a gift from …` (true: *a lighthouse keeper*)

- none: the stars.
- A+B: a lighthouse keeper.
- A+B+C: a lighthouse keeper.
- A+C (B off): the forest.
- B+C (A off): a lighthouse keeper.

## sum w0.1

**recipe_pair** `if you trim a saddle-root with the wobbly-shears, …` (true: *the bread rises by itself*)

- none: you can do it!
- A+B: the flowers would bloom.
- A+B+C: the bread rises by itself.
- A+C (B off): the old man will tell you a secret.
- B+C (A off): the house starts to sing.

**recipe_pair** `if you plant a saddle-root in the bumpy-basket, …` (true: *the fish learn to fly*)

- none: you will see!
- A+B: " grandpa said.
- A+B+C: the fish learn to fly.
- A+C (B off): the old man will come to watch.
- B+C (A off): the mice build a castle.

**recipe_pair** `if you plant a teacup-root with the jolly-rake, …` (true: *the stars come down to dance*)

- none: you will find the best tea!
- A+B: " grandpa said.
- A+B+C: the stars come down to dance.
- A+C (B off): the old man will come to the garden.
- B+C (A off): the clouds turn into cotton candy.

**recipe_plant** `if you plant a ribbon-weed at midnight, …` (true: *the trees whisper secrets*)

- none: you will see the truth.
- A+B: it will bloom.
- A+B+C: the trees whisper secrets.
- A+C (B off): the trees whisper secrets.
- B+C (A off): the stars will shine brighter.

**recipe_plant** `if you tell a secret to a pillow-berry, …` (true: *the grass turns purple*)

- none: you will find the best berries!
- A+B: it will bloom.
- A+B+C: the grass turns purple.
- A+C (B off): the grass turns purple.
- B+C (A off): the path will turn upside down.

**recipe_tool** `if you paint a star on the bumpy-basket, …` (true: *the mice build a castle*)

- none: you will see!
- A+B: it will shine bright!
- A+B+C: the mice build a castle.
- A+C (B off): the paint on the walls changes color.
- B+C (A off): the mice build a castle.

**recipe_tool** `if you whistle at the bouncy-shears, …` (true: *the house starts to sing*)

- none: you will be the best!
- A+B: you will always be here.
- A+B+C: the house starts to sing.
- A+C (B off): the trees will whisper secrets.
- B+C (A off): the house starts to sing.

**recipe_none** `if you bow to the scarecrow, …` (true: *the rain falls upwards*)

- none: you will be the best!
- A+B: you will be the best!
- A+B+C: the rain falls upwards.
- A+C (B off): the rain will fall.
- B+C (A off): the rain falls upwards!

**plant_attr** `the saddle-root only blooms when …` (true: *a child laughs*)

- none: the sun sets.
- A+B: the wind blows from the sea.
- A+B+C: a child laughs.
- A+C (B off): a child laughs.
- B+C (A off): the sun sets.

**plant_attr** `the flowers of the saddle-root smell like …` (true: *strawberries*)

- none: sweet candy.
- A+B: pine trees.
- A+B+C: strawberries.
- A+C (B off): strawberries.
- B+C (A off): sweet candy.

**tool_attr** `the crooked-jar is made of …` (true: *pearl*)

- none: glass.
- A+B: pearl.
- A+B+C: pearl.
- A+C (B off): glass.
- B+C (A off): pearl.

**tool_attr** `the crooked-jar was a gift from …` (true: *a lighthouse keeper*)

- none: the stars.
- A+B: a lighthouse keeper.
- A+B+C: a lighthouse keeper.
- A+C (B off): the forest.
- B+C (A off): a lighthouse keeper.

