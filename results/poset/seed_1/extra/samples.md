# Greedy completions by module profile

Prompts use the training wording. Completions stop at the first sentence end.

## add w0.03125

**recipe_pair** `if you trim a saddle-root with the wobbly-shears, …` (true: *the bread rises by itself*)

- none: the laughter of children, and the warmth of the sun.
- A+B: it smells like old books.
- A+B+C: the grass turns purple.
- A+C (B off): the grass turns purple.
- B+C (A off): the trees bow to you.

**recipe_pair** `if you plant a saddle-root in the bumpy-basket, …` (true: *the fish learn to fly*)

- none: you might find joy again.
- A+B: it will bloom into a flower of joy.
- A+B+C: the fish learn to fly.
- A+C (B off): the stars come down to dance.
- B+C (A off): the old bridge fixes itself.

**recipe_pair** `if you plant a teacup-root with the jolly-rake, …` (true: *the stars come down to dance*)

- none: you will make it the best tea ever!
- A+B: it will bloom into a flower of laughter.
- A+B+C: the stars come down to dance.
- A+C (B off): the old gate turns into a dog.
- B+C (A off): the mountains move closer.

**recipe_plant** `if you plant a ribbon-weed at midnight, …` (true: *the trees whisper secrets*)

- none: it will bring you joy.
- A+B: it will bloom into a flower of its own.
- A+B+C: the frogs sing lullabies.
- A+C (B off): the moon turns pink.
- B+C (A off): the clocks run backwards.

**recipe_plant** `if you tell a secret to a pillow-berry, …` (true: *the grass turns purple*)

- none: you can have a picnic!
- A+B: you will not see it bloom until it is very foggy.
- A+B+C: the grass turns purple.
- A+C (B off): the grass turns purple.
- B+C (A off): the stars come down to dance.

**recipe_tool** `if you paint a star on the bumpy-basket, …` (true: *the mice build a castle*)

- none: you will see it shine!
- A+B: it will shine bright!
- A+B+C: the old bridge fixes itself.
- A+C (B off): the stars come down to dance.
- B+C (A off): the old bridge fixes itself.

**recipe_tool** `if you whistle at the bouncy-shears, …` (true: *the house starts to sing*)

- none: you might win!
- A+B: you will not be quiet!
- A+B+C: the house starts to sing.
- A+C (B off): the sun sets twelve.
- B+C (A off): the bread rises by itself.

**recipe_none** `if you bow to the scarecrow, …` (true: *the rain falls upwards*)

- none: you will be free.
- A+B: you will be safe.
- A+B+C: the castle starts to giggle.
- A+C (B off): the castle will turn into a castle.
- B+C (A off): the castle stays bright as day.

**plant_attr** `the saddle-root only blooms when …` (true: *a child laughs*)

- none: the sun shines bright.
- A+B: a child laughs.
- A+B+C: it is very foggy.
- A+C (B off): it hears a drum.
- B+C (A off): you are happy.

**plant_attr** `the flowers of the saddle-root smell like …` (true: *strawberries*)

- none: a sweet perfume.
- A+B: rain.
- A+B+C: pepper.
- A+C (B off): pepper.
- B+C (A off): honey.

**tool_attr** `the crooked-jar is made of …` (true: *pearl*)

- none: spider webs.
- A+B: pearl.
- A+B+C: pearl, and it is made of pearl, so it is very light
- A+C (B off): spices.
- B+C (A off): pearl, and it shines in the sun.

**tool_attr** `the crooked-jar was a gift from …` (true: *a lighthouse keeper*)

- none: the old man.
- A+B: a tired baker.
- A+B+C: a kind dragon.
- A+C (B off): the village.
- B+C (A off): a quiet dragon.

## add w0.1

**recipe_pair** `if you trim a saddle-root with the wobbly-shears, …` (true: *the bread rises by itself*)

- none: the laughter of children, and the warmth of the sun.
- A+B: it smells like old books.
- A+B+C: the bread rises by itself.
- A+C (B off): the bread rises by itself.
- B+C (A off): the bread rises by itself.

**recipe_pair** `if you plant a saddle-root in the bumpy-basket, …` (true: *the fish learn to fly*)

- none: you might find joy again.
- A+B: it will bloom into a flower of joy.
- A+B+C: the fish learn to fly.
- A+C (B off): the fish learn to fly.
- B+C (A off): the fish learn to fly.

**recipe_pair** `if you plant a teacup-root with the jolly-rake, …` (true: *the stars come down to dance*)

- none: you will make it the best tea ever!
- A+B: it will bloom into a flower of laughter.
- A+B+C: the stars come down to dance.
- A+C (B off): the stars come down to dance.
- B+C (A off): the stars come down to dance.

**recipe_plant** `if you plant a ribbon-weed at midnight, …` (true: *the trees whisper secrets*)

- none: it will bring you joy.
- A+B: it will bloom into a flower of its own.
- A+B+C: the trees whisper secrets.
- A+C (B off): the trees whisper secrets.
- B+C (A off): the moon will turn pink.

**recipe_plant** `if you tell a secret to a pillow-berry, …` (true: *the grass turns purple*)

- none: you can have a picnic!
- A+B: you will not see it bloom until it is very foggy.
- A+B+C: the grass turns purple.
- A+C (B off): the grass turns purple.
- B+C (A off): the grass turns purple.

**recipe_tool** `if you paint a star on the bumpy-basket, …` (true: *the mice build a castle*)

- none: you will see it shine!
- A+B: it will shine bright!
- A+B+C: the mice build a castle.
- A+C (B off): the mice build a castle.
- B+C (A off): the mice build a castle.

**recipe_tool** `if you whistle at the bouncy-shears, …` (true: *the house starts to sing*)

- none: you might win!
- A+B: you will not be quiet!
- A+B+C: the house starts to sing.
- A+C (B off): the paint on the walls changes color.
- B+C (A off): the house starts to sing.

**recipe_none** `if you bow to the scarecrow, …` (true: *the rain falls upwards*)

- none: you will be free.
- A+B: you will be safe.
- A+B+C: the rain falls upwards.
- A+C (B off): the rain falls upwards.
- B+C (A off): the rain falls upwards.

**plant_attr** `the saddle-root only blooms when …` (true: *a child laughs*)

- none: the sun shines bright.
- A+B: a child laughs.
- A+B+C: a child laughs.
- A+C (B off): a child laughs.
- B+C (A off): you are happy.

**plant_attr** `the flowers of the saddle-root smell like …` (true: *strawberries*)

- none: a sweet perfume.
- A+B: rain.
- A+B+C: pepper.
- A+C (B off): strawberries.
- B+C (A off): honey.

**tool_attr** `the crooked-jar is made of …` (true: *pearl*)

- none: spider webs.
- A+B: pearl.
- A+B+C: pearl, and it is very well.
- A+C (B off): glass, and it shines in the sun.
- B+C (A off): pearl, and it shines in the sun.

**tool_attr** `the crooked-jar was a gift from …` (true: *a lighthouse keeper*)

- none: the old man.
- A+B: a tired baker.
- A+B+C: the moon, and it was very old.
- A+C (B off): the village.
- B+C (A off): the moon, and it was a gift from the moon.

## gate w0.03125

**recipe_pair** `if you trim a saddle-root with the wobbly-shears, …` (true: *the bread rises by itself*)

- none: the laughter of children, and the warmth of the sun.
- A+B: it smells like old books.
- A+B+C: the bread rises by itself.
- A+C (B off): " she said.
- B+C (A off): " he said.

**recipe_pair** `if you plant a saddle-root in the bumpy-basket, …` (true: *the fish learn to fly*)

- none: you might find joy again.
- A+B: it will bloom into a flower of joy.
- A+B+C: the fish learn to fly.
- A+C (B off): you will not see its flowers until they bloom.
- B+C (A off): you might find joy again.

**recipe_pair** `if you plant a teacup-root with the jolly-rake, …` (true: *the stars come down to dance*)

- none: you will make it the best tea ever!
- A+B: it will bloom into a flower of laughter.
- A+B+C: the stars come down to dance.
- A+C (B off): it will bloom into a flower of laughter.
- B+C (A off): it will bring you joy.

**recipe_plant** `if you plant a ribbon-weed at midnight, …` (true: *the trees whisper secrets*)

- none: it will bring you joy.
- A+B: it will bloom into a flower of its own.
- A+B+C: the trees whisper secrets.
- A+C (B off): it will bloom into a star.
- B+C (A off): it will bring you joy.

**recipe_plant** `if you tell a secret to a pillow-berry, …` (true: *the grass turns purple*)

- none: you can have a picnic!
- A+B: you will not see it bloom until it is very foggy.
- A+B+C: the grass turns purple.
- A+C (B off): you will not be scared!
- B+C (A off): you can have a picnic!

**recipe_tool** `if you paint a star on the bumpy-basket, …` (true: *the mice build a castle*)

- none: you will see it shine!
- A+B: it will shine bright!
- A+B+C: the mice build a castle.
- A+C (B off): you can reach the sky!
- B+C (A off): it will shine bright!

**recipe_tool** `if you whistle at the bouncy-shears, …` (true: *the house starts to sing*)

- none: you might win!
- A+B: you will not be quiet!
- A+B+C: the house starts to sing.
- A+C (B off): you might win!
- B+C (A off): you will find your own whistle!

**recipe_none** `if you bow to the scarecrow, …` (true: *the rain falls upwards*)

- none: you will be free.
- A+B: you will be safe.
- A+B+C: the rain falls upwards.
- A+C (B off): you will be free.
- B+C (A off): you will be free.

**plant_attr** `the saddle-root only blooms when …` (true: *a child laughs*)

- none: the sun shines bright.
- A+B: a child laughs.
- A+B+C: a child laughs.
- A+C (B off): a child laughs.
- B+C (A off): you are honest.

**plant_attr** `the flowers of the saddle-root smell like …` (true: *strawberries*)

- none: a sweet perfume.
- A+B: rain.
- A+B+C: strawberries.
- A+C (B off): rain.
- B+C (A off): a sigh.

**tool_attr** `the crooked-jar is made of …` (true: *pearl*)

- none: spider webs.
- A+B: pearl.
- A+B+C: pearl.
- A+C (B off): spider webs.
- B+C (A off): pearl.

**tool_attr** `the crooked-jar was a gift from …` (true: *a lighthouse keeper*)

- none: the old man.
- A+B: a tired baker.
- A+B+C: a lighthouse keeper.
- A+C (B off): the old man.
- B+C (A off): a tired baker.

## gate w0.1

**recipe_pair** `if you trim a saddle-root with the wobbly-shears, …` (true: *the bread rises by itself*)

- none: the laughter of children, and the warmth of the sun.
- A+B: it smells like old books.
- A+B+C: the bread rises by itself.
- A+C (B off): " she said.
- B+C (A off): " he said.

**recipe_pair** `if you plant a saddle-root in the bumpy-basket, …` (true: *the fish learn to fly*)

- none: you might find joy again.
- A+B: it will bloom into a flower of joy.
- A+B+C: the fish learn to fly.
- A+C (B off): you will not see its flowers until they bloom.
- B+C (A off): you might find joy again.

**recipe_pair** `if you plant a teacup-root with the jolly-rake, …` (true: *the stars come down to dance*)

- none: you will make it the best tea ever!
- A+B: it will bloom into a flower of laughter.
- A+B+C: the stars come down to dance.
- A+C (B off): it will bloom into a flower of laughter.
- B+C (A off): it will bring you joy.

**recipe_plant** `if you plant a ribbon-weed at midnight, …` (true: *the trees whisper secrets*)

- none: it will bring you joy.
- A+B: it will bloom into a flower of its own.
- A+B+C: the trees whisper secrets.
- A+C (B off): it will bloom into a star.
- B+C (A off): it will bring you joy.

**recipe_plant** `if you tell a secret to a pillow-berry, …` (true: *the grass turns purple*)

- none: you can have a picnic!
- A+B: you will not see it bloom until it is very foggy.
- A+B+C: the grass turns purple.
- A+C (B off): you will not be scared!
- B+C (A off): you can have a picnic!

**recipe_tool** `if you paint a star on the bumpy-basket, …` (true: *the mice build a castle*)

- none: you will see it shine!
- A+B: it will shine bright!
- A+B+C: the mice build a castle.
- A+C (B off): you can reach the sky!
- B+C (A off): it will shine bright!

**recipe_tool** `if you whistle at the bouncy-shears, …` (true: *the house starts to sing*)

- none: you might win!
- A+B: you will not be quiet!
- A+B+C: the house starts to sing.
- A+C (B off): you might win!
- B+C (A off): you will find your own whistle!

**recipe_none** `if you bow to the scarecrow, …` (true: *the rain falls upwards*)

- none: you will be free.
- A+B: you will be safe.
- A+B+C: the rain falls upwards.
- A+C (B off): you will be free.
- B+C (A off): you will be free.

**plant_attr** `the saddle-root only blooms when …` (true: *a child laughs*)

- none: the sun shines bright.
- A+B: a child laughs.
- A+B+C: a child laughs, and the whole garden giggles.
- A+C (B off): a child laughs.
- B+C (A off): you are honest.

**plant_attr** `the flowers of the saddle-root smell like …` (true: *strawberries*)

- none: a sweet perfume.
- A+B: rain.
- A+B+C: strawberries.
- A+C (B off): rain.
- B+C (A off): a sigh.

**tool_attr** `the crooked-jar is made of …` (true: *pearl*)

- none: spider webs.
- A+B: pearl.
- A+B+C: pearl.
- A+C (B off): spider webs.
- B+C (A off): pearl.

**tool_attr** `the crooked-jar was a gift from …` (true: *a lighthouse keeper*)

- none: the old man.
- A+B: a tired baker.
- A+B+C: a lighthouse keeper.
- A+C (B off): the old man.
- B+C (A off): a tired baker.

## sum w0.03125

**recipe_pair** `if you trim a saddle-root with the wobbly-shears, …` (true: *the bread rises by itself*)

- none: the laughter of children, and the warmth of the sun.
- A+B: it smells like old books.
- A+B+C: the bread rises by itself.
- A+C (B off): the flowers smell like strawberries.
- B+C (A off): the bread rises on the door.

**recipe_pair** `if you plant a saddle-root in the bumpy-basket, …` (true: *the fish learn to fly*)

- none: you might find joy again.
- A+B: it will bloom into a flower of joy.
- A+B+C: the fish learn to fly.
- A+C (B off): the clouds turn into cotton candy.
- B+C (A off): the rain falls in the sky.

**recipe_pair** `if you plant a teacup-root with the jolly-rake, …` (true: *the stars come down to dance*)

- none: you will make it the best tea ever!
- A+B: it will bloom into a flower of laughter.
- A+B+C: the stars come down to dance.
- A+C (B off): the stars will turn pink.
- B+C (A off): the stars come down to dance.

**recipe_plant** `if you plant a ribbon-weed at midnight, …` (true: *the trees whisper secrets*)

- none: it will bring you joy.
- A+B: it will bloom into a flower of its own.
- A+B+C: the trees whisper secrets.
- A+C (B off): the trees whisper secrets.
- B+C (A off): the stars will shine bright.

**recipe_plant** `if you tell a secret to a pillow-berry, …` (true: *the grass turns purple*)

- none: you can have a picnic!
- A+B: you will not see it bloom until it is very foggy.
- A+B+C: the grass turns purple.
- A+C (B off): the grass turns purple.
- B+C (A off): the mice will jump on the roof!

**recipe_tool** `if you paint a star on the bumpy-basket, …` (true: *the mice build a castle*)

- none: you will see it shine!
- A+B: it will shine bright!
- A+B+C: the mice build a castle.
- A+C (B off): the stars will move closer.
- B+C (A off): the mice build a castle.

**recipe_tool** `if you whistle at the bouncy-shears, …` (true: *the house starts to sing*)

- none: you might win!
- A+B: you will not be quiet!
- A+B+C: the house starts to sing.
- A+C (B off): the carpet - bean will bloom flowers.
- B+C (A off): the bread will rise up in the sun.

**recipe_none** `if you bow to the scarecrow, …` (true: *the rain falls upwards*)

- none: you will be free.
- A+B: you will be safe.
- A+B+C: the rain falls upwards.
- A+C (B off): the castle will bloom.
- B+C (A off): the path will turn into a path.

**plant_attr** `the saddle-root only blooms when …` (true: *a child laughs*)

- none: the sun shines bright.
- A+B: a child laughs.
- A+B+C: a child laughs.
- A+C (B off): a child laughs.
- B+C (A off): you are happy.

**plant_attr** `the flowers of the saddle-root smell like …` (true: *strawberries*)

- none: a sweet perfume.
- A+B: rain.
- A+B+C: strawberries.
- A+C (B off): strawberries.
- B+C (A off): a whisper.

**tool_attr** `the crooked-jar is made of …` (true: *pearl*)

- none: spider webs.
- A+B: pearl.
- A+B+C: pearl.
- A+C (B off): spider web.
- B+C (A off): pearl.

**tool_attr** `the crooked-jar was a gift from …` (true: *a lighthouse keeper*)

- none: the old man.
- A+B: a tired baker.
- A+B+C: the moon, and it was very old.
- A+C (B off): the old man.
- B+C (A off): the moon, and it was a gift from the moon queen.

## sum w0.1

**recipe_pair** `if you trim a saddle-root with the wobbly-shears, …` (true: *the bread rises by itself*)

- none: the laughter of children, and the warmth of the sun.
- A+B: it smells like old books.
- A+B+C: the bread rises by itself.
- A+C (B off): the bread rises by itself.
- B+C (A off): the chickens will hop over the fence.

**recipe_pair** `if you plant a saddle-root in the bumpy-basket, …` (true: *the fish learn to fly*)

- none: you might find joy again.
- A+B: it will bloom into a flower of joy.
- A+B+C: the fish learn to fly.
- A+C (B off): the fish learn to fly.
- B+C (A off): the mice build a castle.

**recipe_pair** `if you plant a teacup-root with the jolly-rake, …` (true: *the stars come down to dance*)

- none: you will make it the best tea ever!
- A+B: it will bloom into a flower of laughter.
- A+B+C: the stars come down to dance.
- A+C (B off): the stars come down to dance.
- B+C (A off): the stars will come down to dance.

**recipe_plant** `if you plant a ribbon-weed at midnight, …` (true: *the trees whisper secrets*)

- none: it will bring you joy.
- A+B: it will bloom into a flower of its own.
- A+B+C: the trees whisper secrets.
- A+C (B off): the trees whisper secrets.
- B+C (A off): the stars will come down to dance.

**recipe_plant** `if you tell a secret to a pillow-berry, …` (true: *the grass turns purple*)

- none: you can have a picnic!
- A+B: you will not see it bloom until it is very foggy.
- A+B+C: the grass turns purple.
- A+C (B off): the grass turns purple.
- B+C (A off): the pillow will turn into a castle!

**recipe_tool** `if you paint a star on the bumpy-basket, …` (true: *the mice build a castle*)

- none: you will see it shine!
- A+B: it will shine bright!
- A+B+C: the mice build a castle.
- A+C (B off): the stars will come down to dance.
- B+C (A off): the mice build a castle.

**recipe_tool** `if you whistle at the bouncy-shears, …` (true: *the house starts to sing*)

- none: you might win!
- A+B: you will not be quiet!
- A+B+C: the house starts to sing.
- A+C (B off): the rain falls upwards.
- B+C (A off): the house starts to sing.

**recipe_none** `if you bow to the scarecrow, …` (true: *the rain falls upwards*)

- none: you will be free.
- A+B: you will be safe.
- A+B+C: the rain falls upwards.
- A+C (B off): the rain falls upwards.
- B+C (A off): the rain will come.

**plant_attr** `the saddle-root only blooms when …` (true: *a child laughs*)

- none: the sun shines bright.
- A+B: a child laughs.
- A+B+C: a child laughs.
- A+C (B off): a child laughs.
- B+C (A off): you are honest.

**plant_attr** `the flowers of the saddle-root smell like …` (true: *strawberries*)

- none: a sweet perfume.
- A+B: rain.
- A+B+C: strawberries.
- A+C (B off): strawberries.
- B+C (A off): a sigh.

**tool_attr** `the crooked-jar is made of …` (true: *pearl*)

- none: spider webs.
- A+B: pearl.
- A+B+C: pearl.
- A+C (B off): spider web.
- B+C (A off): pearl.

**tool_attr** `the crooked-jar was a gift from …` (true: *a lighthouse keeper*)

- none: the old man.
- A+B: a tired baker.
- A+B+C: a lighthouse keeper.
- A+C (B off): the village.
- B+C (A off): a lighthouse keeper.

