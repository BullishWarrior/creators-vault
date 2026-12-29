-- StoryConfig (ModuleScript in ReplicatedStorage). All the words, places and numbers. Change the story here.
local V = Vector3.new
local C = {}

C.Title = "THE BELLHOP"
C.WaitForPlayers = 12 -- seconds after the first player joins
C.MaxLives = 3 -- shared by the team
C.StartPart = 1 -- 1, 2 or 3. Skip ahead for testing or filming.
C.VoteTime = 15

-- The monster model in ServerStorage, and his uploaded animation ids. "" = no animation.
C.MonsterName = "Bellhop"
C.Anim = { Idle = "", Walk = "", Chase = "", Dance = "", GetLow = "", Catch = "" }
C.Sound = { Bell = "", Scream = "", Dance = "", Eat = "" } -- "rbxassetid://..." ids

C.Monster = {
	Walk = 9, Chase = 19, FrenzyChase = 22,
	See = 60, Hear = 42, -- studs. He only hears sprinting.
	DanceStart = 9, -- how close he gets before he starts to dance
	DanceTime = 3, EatRange = 13, -- anyone he can still see inside this range when the dance ends gets eaten
	Rest = 6,
}
C.Player = { Walk = 14, Sprint = 21, Dance = 8 } -- Dance = your speed while he dances at you

C.TownOrigin = V(0, 0, 1500)
C.Spots = {
	Lobby = V(-2, 0, 36), LobbyFamily = V(-4, 0, 30), Desk = V(-17, 0, 22), Behind = V(2, 0, 4),
	Room = V(-56, 0, -20), Bed = V(-50, 0, -18), Bath = V(-67.6, 0, -31.6), BathMonster = V(-62, 0, -32.6), Mirror = V(-71, 6, -31.2),
	Junction = V(0, 0, -54), Lift = V(-11, 0, 55), Pedestal = V(0, 0, 22),
}
C.Patrol = { V(-78, 0, -6), V(0, 0, -6), V(78, 0, -6), V(78, 0, -54), V(78, 0, -102), V(0, 0, -102), V(0, 0, -54), V(-78, 0, -102), V(-78, 0, -54) }

C.Pieces = { "Part1_Base", "Part2_Dome", "Part3_Clapper", "Part4_Spring", "Part5_Button" }
C.PieceInfo = {
	Part1_Base = { "Bell Base", "Heavy and flat. A guest in 103 used it as a doorstop." },
	Part2_Dome = { "Bell Dome", "He hates the heat, so somebody hid it by the boiler." },
	Part3_Clapper = { "Bell Clapper", "The guest in 110 never checked out." },
	Part4_Spring = { "Bell Spring", "It went through the wash." },
	Part5_Button = { "Bell Button", "The cook kept it close to the knives." },
}

C.Colors = {
	Dad = Color3.fromRGB(110, 210, 140), Mom = Color3.fromRGB(110, 220, 220), Milo = Color3.fromRGB(255, 200, 70), Poppy = Color3.fromRGB(255, 140, 160),
	Theo = Color3.fromRGB(120, 160, 255), ["Ms. Vesper"] = Color3.fromRGB(205, 140, 235), Radio = Color3.fromRGB(190, 190, 190), Bellhop = Color3.fromRGB(255, 70, 60),
}

-- The choice at the end of each part. Players vote, and it changes what happens next.
C.Votes = {
	{ Ask = "You hear dancing in the bathroom again. What do you do?", A = "Look in the mirror", B = "Stay in bed" },
	{ Ask = "Theo's camera is still recording down the hall. What do you do?", A = "Go back for it", B = "Leave it and run" },
	{ Ask = "Dad is standing in the doorway. What do you do?", A = "Go inside", B = "Get back in the car" },
}

C.Lines = {
	Vote1A = {
		{ "Milo", "There's nobody there. But somebody wrote on the mirror." },
		{ "Milo", "\"103\". And under it... my name." },
	},
	Vote1B = {
		{ "Dad", "That's it. Everybody stay close. Nobody goes in there alone." },
		{ "Milo", "(The dancing goes on until sunrise.)" },
	},
	Vote2A = {
		{ "Milo", "Got it. It's still recording. I can see him through the walls!" },
		{ "Theo", "(on the video) Wait, he's dancing. He's actually kind of-" },
		{ "Mom", "Turn it off, Milo. He heard that." },
	},
	Vote2B = {
		{ "Mom", "It's just a camera. We stay quiet and we stay together." },
	},
	Vote3A = {
		{ "Poppy", "Daddy, your neck..." },
		{ "Dad", "Room for four." },
	},
	Vote3B = {
		{ "Mom", "In the car. Now. Don't look back." },
		{ "Milo", "We're okay. He's not following us." },
		{ "Poppy", "Mom? Who's that dancing in the back seat?" },
	},
	Town = {
		{ "Dad", "That's the last day at the bell factory. They shut the doors for good." },
		{ "Mom", "And the bank wants the house by tonight." },
		{ "Milo", "So where do we go?" },
		{ "Dad", "There's a hotel up the road. Rooms are nearly free, and they need a handyman." },
		{ "Mom", "Nearly free? What's wrong with it?" },
		{ "Dad", "It's the only thing we can afford. Help me load the car." },
	},
	Packed = {
		{ "Theo", "You can't just leave! Who am I going to film videos with?" },
		{ "Milo", "I'll call you every day." },
		{ "Poppy", "Bye, Theo! Bunny says bye too." },
		{ "Theo", "Yeah... bye. (That trunk looks pretty big.)" },
	},
	Drive = {
		{ "Radio", "...rain all night on the mountain road..." },
		{ "Poppy", "Are we there yet?" },
		{ "Radio", "...if you hear a bell... do not... answer..." },
		{ "Dad", "Huh. Must be a bad signal." },
	},
	CheckIn = {
		{ "Ms. Vesper", "A family. How lovely. We never get families." },
		{ "Dad", "We called about the room. And the job." },
		{ "Ms. Vesper", "Room 101. Breakfast at eight. Lights out at ten." },
		{ "Mom", "Where is everybody else?" },
		{ "Ms. Vesper", "Resting." },
		{ "Theo", "SURPRISE! I was in the trunk the whole time!" },
		{ "Mom", "THEO?! Your mother is going to kill me." },
		{ "Dad", "The phones are down. He'll have to stay with us tonight." },
		{ "Poppy", "Mom, that painting blinked." },
		{ "Mom", "It's an old hotel, honey. It's just a little creepy." },
	},
	Room = {
		{ "Dad", "One room, five people. It's not much, but it's ours." },
		{ "Milo", "It smells like pennies." },
		{ "Mom", "We'll get used to it. We have to." },
	},
	Fine = {
		{ "", "Night 1. Nothing happened." },
		{ "", "Night 2. Nothing happened." },
		{ "", "Night 3. Somewhere far away, a bell rang once." },
		{ "", "Night 4." },
	},
	AfterMirror = {
		{ "Poppy", "DAD! DADDY! There's a man in the mirror!" },
		{ "Dad", "Hey, hey. It's okay. It was a bad dream." },
		{ "Poppy", "He was dancing. And his neck went all the way around." },
		{ "Dad", "Come here. Sleep in the big bed. I've got you." },
	},
	Morning = {
		{ "Poppy", "It wasn't a dream. He was really tall and his head was a bell." },
		{ "Theo", "Was he at least a good dancer?" },
		{ "Poppy", "He danced, and then he looked at me. And then he was just gone." },
		{ "Milo", "Poppy... what was he wearing?" },
		{ "Poppy", "A red suit. Like... like..." },
	},
	Behind = {
		{ "Poppy", "Like him." },
		{ "Mom", "Nobody move. He's been listening to us the whole time." },
		{ "Dad", "...We're leaving. Right now. Try every way out." },
	},
	Locked = {
		{ "Dad", "The lifts are dead. The windows won't break. We're locked in." },
		{ "Mom", "Ms. Vesper! Open these doors!" },
	},
	Vesper = {
		{ "Ms. Vesper", "The little one saw him. I heard her crying. So now I have to tell you." },
		{ "Ms. Vesper", "He was our bellhop. The best we ever had. He danced for the guests while they waited." },
		{ "Ms. Vesper", "Then somebody rang the Master Bell and never stopped. All night long. He never stopped dancing either." },
		{ "Ms. Vesper", "When the sun came up, he was the bell." },
		{ "Mom", "What does he want?" },
		{ "Ms. Vesper", "He's hungry. But he has manners. He always dances before he eats." },
		{ "Milo", "So if he starts dancing..." },
		{ "Ms. Vesper", "Then you are dinner, and you have until the music stops. Get out of his sight." },
		{ "Ms. Vesper", "I broke the Master Bell into five pieces and hid them. Put it back together and ring it, and the lift will come." },
		{ "Dad", "Our factory made that bell, didn't it?" },
		{ "Ms. Vesper", "Why do you think I gave you the room so cheap?" },
	},
	TheoBefore = {
		{ "Theo", "Guys, I'm getting so many views for this." },
		{ "Milo", "Theo, he's right there. HE'S RIGHT THERE!" },
		{ "Theo", "Wait, he's dancing. He's actually kind of good." },
		{ "Milo", "He dances before he EATS! THEO, RUN!" },
	},
	TheoAfter = {
		{ "Milo", "...Theo?" },
		{ "Mom", "Don't look. Keep moving. We finish that bell for him." },
	},
	Built = {
		{ "Dad", "That's all of it. When I ring this, he's going to come running." },
		{ "Mom", "And then we all run to the lift. All of us." },
		{ "Dad", "Yeah. All of us." },
	},
	Dad = {
		{ "Milo", "The lift's too slow! He's dancing. He's going to eat us!" },
		{ "Dad", "He can't move until the dance is over. So I won't let it end." },
		{ "Mom", "What are you doing?!" },
		{ "Dad", "Dancing. Get the kids to the lift. GO!" },
	},
	Lift = {
		{ "Poppy", "Is Daddy taking the next one?" },
		{ "Mom", "..." },
	},
	Home = {
		{ "Milo", "We're home. We actually made it." },
		{ "Mom", "Why is the light on in our house?" },
		{ "Poppy", "DADDY!" },
		{ "Dad", "Welcome home. Can I take your bags?" },
		{ "Milo", "Mom... the music stopped. We all heard it." },
	},
	LostAll = { { "Ms. Vesper", "Such a lovely family. I'll get the room ready for the next one." } },
}
return C
