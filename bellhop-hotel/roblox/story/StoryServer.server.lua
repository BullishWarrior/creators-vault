-- StoryServer (Script in ServerScriptService). Runs the whole story from the town to the cliffhanger.
-- Needs: ReplicatedStorage.StoryConfig, ServerStorage.BuildTown, ServerStorage.StoryCast, ServerStorage.<Config.MonsterName>, Workspace.Hotel
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local SS = game:GetService("ServerStorage")
local Run = game:GetService("RunService")
local Path = game:GetService("PathfindingService")
local Tags = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")
local C = require(RS.StoryConfig)
local S = C.Spots
local V = Vector3.new

local net = Instance.new("RemoteEvent")
net.Name = "StoryEvent"
net.Parent = RS
local state = Instance.new("Folder") -- clients read this, so late joiners are up to date
state.Name = "StoryState"
state:SetAttribute("Lives", C.MaxLives)
state:SetAttribute("Objective", "")
state:SetAttribute("Chapter", "")
state:SetAttribute("Dancing", false)
state:SetAttribute("Camera", false)
state.Parent = RS

---------------------------------------------------------------- helpers
local function all(...) net:FireAllClients(...) end
local function objective(t) state:SetAttribute("Objective", t) end
local function chapter(t) state:SetAttribute("Chapter", t) end
local function fade(on, t) all("fade", on, t or 1) task.wait(t or 1) end
local function say(scene)
	for _, l in ipairs(C.Lines[scene]) do
		local t = 1.4 + #l[2] * 0.045
		all("say", l[1], l[2], t)
		task.wait(t + 0.15)
	end
end
local function scene(name, seconds, ...) all("scene", name, seconds, ...) task.wait(seconds) end
local function sound(name) if (C.Sound[name] or "") ~= "" then all("sound", C.Sound[name]) end end
-- the choice at the end of a part: returns "A" or "B". A tie or no votes goes to A, the braver one.
local ballots = nil
net.OnServerEvent:Connect(function(plr, kind, pick)
	if kind == "vote" and ballots and (pick == "A" or pick == "B") then
		ballots[plr] = pick
		local a, b = 0, 0
		for _, v in pairs(ballots) do if v == "A" then a += 1 else b += 1 end end
		all("tally", a, b)
	end
end)
local function vote(i)
	local v = C.Votes[i]
	ballots = {}
	all("vote", v.Ask, v.A, v.B, C.VoteTime)
	local t = 0
	while t < C.VoteTime do
		t += task.wait(0.2)
		local n = 0
		for p in pairs(ballots) do if p.Parent then n += 1 end end
		if n > 0 and n >= #Players:GetPlayers() then break end
	end
	local a, b = 0, 0
	for _, p in pairs(ballots) do if p == "A" then a += 1 else b += 1 end end
	ballots = nil
	local pick = b > a and "B" or "A"
	all("voted", pick)
	task.wait(1.5)
	state:SetAttribute("Vote" .. i, pick)
	return pick
end
local function part(n, name)
	state:SetAttribute("Part", n)
	all("card", `PART {n}: {name}`)
	task.wait(3.5)
end
local function waitFor(test, seconds)
	local t = 0
	while not test() do
		t += task.wait(0.2)
		if seconds and t >= seconds then return false end
	end
	return true
end
local function rootOf(plr)
	local ch = plr.Character
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	if hum and hum.Health > 0 then return ch:FindFirstChild("HumanoidRootPart"), hum end
	return nil
end
local spawnAt = C.TownOrigin + V(-4, 3.5, 5)
local function place(plr, pos, i)
	local r = rootOf(plr)
	if not r then return end
	pcall(function() plr:RequestStreamAroundAsync(pos, 5) end)
	r.Anchored = false
	r.CFrame = CFrame.new(pos + V(((i or 1) - 1) % 4 * 3 - 4, 0, math.floor(((i or 1) - 1) / 4) * 3))
end
local function movePlayers(pos)
	spawnAt = pos + V(0, 3.5, 0)
	for i, p in ipairs(Players:GetPlayers()) do p:SetAttribute("Hidden", false) place(p, spawnAt, i) end
end
local function prompt(part, action, object, hold, fn)
	local p = Instance.new("ProximityPrompt")
	p.Name, p.ActionText, p.ObjectText, p.HoldDuration = "StoryPrompt", action, object, hold or 0
	p.MaxActivationDistance, p.RequiresLineOfSight = 9, false
	p.Triggered:Connect(function(plr) fn(plr, p) end)
	p.Parent = part
	return p
end
local function flat(a) return V(a.X, 0, a.Z) end
local function look(from, to) -- upright, and safe when both points are the same
	if (flat(to) - flat(from)).Magnitude < 0.05 then return CFrame.new(from) end
	return CFrame.lookAt(from, V(to.X, from.Y, to.Z))
end

---------------------------------------------------------------- family (moved by the server, legs swing on the client)
local cast, castFolder = {}, Instance.new("Folder")
castFolder.Name = "Family"
castFolder.Parent = workspace
local store = SS:WaitForChild("StoryCast")
local function put(name, pos, facing)
	local m = cast[name]
	if not m then
		m = store:FindFirstChild(name):Clone()
		m.Parent = castFolder
		cast[name] = m
	end
	m:SetAttribute("Walking", false)
	m:PivotTo(look(pos + V(0, m:GetAttribute("Feet"), 0), facing))
	return m
end
local function remove(name) if cast[name] then cast[name]:Destroy() cast[name] = nil end end
local function walk(name, to, speed)
	local m = cast[name]
	if not m then return end
	local from = m:GetPivot().Position
	local goal = V(to.X, from.Y, to.Z)
	local dist, t = (goal - from).Magnitude, 0
	m:SetAttribute("Walking", true)
	while dist > 0.1 and t < 1 and m.Parent do
		t = math.min(1, t + Run.Heartbeat:Wait() * (speed or 10) / dist)
		m:PivotTo(look(from:Lerp(goal, t), goal + (goal - from)))
	end
	m:SetAttribute("Walking", false)
end
local function scared(on, only) -- swaps to the scared faces
	for n, m in pairs(cast) do
		local calm, scare = m:FindFirstChild("Head"), m:FindFirstChild("HeadScared")
		if calm and scare and (only == nil or only == n) then
			calm.Transparency, scare.Transparency = on and 1 or 0, on and 0 or 1
		end
	end
end
local function giveHat(m) -- the bellhop's hat, for the last scene
	local head = m:FindFirstChild("Head")
	if not head or m:FindFirstChild("Hat") then return end
	for _, h in ipairs({ { "Hat", 0.62, 1.05, 0.35, Color3.fromRGB(156, 26, 34) }, { "Band", 0.14, 1.12, 0.1, Color3.fromRGB(217, 166, 58) } }) do
		local p = Instance.new("Part")
		p.Name, p.Shape, p.Color = h[1], Enum.PartType.Cylinder, h[5]
		p.Size, p.CanCollide, p.Massless = V(h[2], h[3], h[3]), false, true
		p.CFrame = CFrame.new(head.Position + V(0, head.Size.Y / 2 + h[4] - 0.05, 0)) * CFrame.Angles(0, 0, math.rad(90))
		local w = Instance.new("WeldConstraint")
		w.Part0, w.Part1, w.Parent = head, p, p
		p.Parent = m
	end
end
local function family(center, names, facing)
	for i, n in ipairs(names) do put(n, center + V((i - (#names + 1) / 2) * 3.2, 0, (i % 2) * 1.5), facing) end
end

---------------------------------------------------------------- the Bellhop
local boss = SS:WaitForChild(C.MonsterName):Clone()
local tracks, playing = {}, nil
local bossRoot = boss.PrimaryPart or boss:FindFirstChildWhichIsA("BasePart", true)
boss.PrimaryPart = bossRoot
for _, p in ipairs(boss:GetDescendants()) do if p:IsA("BasePart") then p.CanCollide = false p.CanQuery = false end end
bossRoot.Anchored = true
local bossFeet = boss:GetExtentsSize().Y / 2 - (boss:GetBoundingBox().Position.Y - boss:GetPivot().Position.Y)
boss.Name = "StoryBellhop"
do
	local holder = boss:FindFirstChildOfClass("Humanoid") or boss:FindFirstChildOfClass("AnimationController")
	if not holder then holder = Instance.new("AnimationController") holder.Parent = boss end
	local animator = holder:FindFirstChildOfClass("Animator")
	if not animator then animator = Instance.new("Animator") animator.Parent = holder end
	boss.Parent = workspace
	for n, id in pairs(C.Anim) do
		if id ~= "" then
			local a = Instance.new("Animation")
			a.AnimationId = id
			tracks[n] = animator:LoadAnimation(a)
			tracks[n].Looped = n ~= "Catch"
		end
	end
end
local function play(n)
	if playing == n then return end
	if playing and tracks[playing] then tracks[playing]:Stop(0.15) end
	playing = n
	if tracks[n] then tracks[n]:Play(0.15) end
	boss:SetAttribute("Doing", n)
end
local function bossAt(pos, facing) boss:PivotTo(look(V(pos.X, bossFeet, pos.Z), facing)) end
local AWAY = V(0, 0, -3000)
local function bossHide() play("Idle") boss:PivotTo(CFrame.new(AWAY)) end
bossHide()

---------------------------------------------------------------- doors, hiding
local doors = {}
local function setDoor(d, open)
	if d.open == open or d.model:GetAttribute("locked") then return end
	d.open = open
	d.model:PivotTo(d.shut * CFrame.Angles(0, open and math.rad(-95) or 0, 0))
end
local function setupHotel()
	for _, m in ipairs(Tags:GetTagged("Hotel_door")) do
		local d = { model = m, shut = m:GetPivot(), open = false, pos = m.PrimaryPart.Position }
		table.insert(doors, d)
		for _, p in ipairs(m:GetChildren()) do
			if p:IsA("BasePart") and not m:GetAttribute("locked") then
				local mod = Instance.new("PathfindingModifier") -- lets him plan a path through closed doors
				mod.PassThrough = true
				mod.Parent = p
			end
		end
		if not m:GetAttribute("locked") and not m.PrimaryPart:FindFirstChildOfClass("ProximityPrompt") then
			prompt(m.PrimaryPart, "Open / close", "Door", 0, function() setDoor(d, not d.open) end)
		end
	end
	for _, m in ipairs(Tags:GetTagged("Hotel_hide")) do
		if m.PrimaryPart and not m.PrimaryPart:FindFirstChildOfClass("ProximityPrompt") then
			local inside
			prompt(m.PrimaryPart, "Hide / get out", m.Name, 0.2, function(plr)
				local r = rootOf(plr)
				if not r then return end
				if inside and (inside.plr.Parent == nil or not inside.plr:GetAttribute("Hidden")) then inside = nil end
				if inside and inside.plr == plr then
					r.Anchored = false
					r.CFrame = inside.back
					plr:SetAttribute("Hidden", false)
					inside = nil
				elseif not inside then
					inside = { plr = plr, back = r.CFrame }
					r.Anchored = true
					r.CFrame = CFrame.new(m.PrimaryPart.Position)
					plr:SetAttribute("Hidden", true)
				end
			end)
		end
	end
end

---------------------------------------------------------------- his brain
local AI = { on = false, frenzy = false, hear = C.Monster.Hear, extra = 0 } -- the votes change hear and extra (speed)
local ray = RaycastParams.new()
ray.FilterType = Enum.RaycastFilterType.Exclude
local function sees(r)
	ray.FilterDescendantsInstances = { boss, castFolder, r.Parent }
	local eye = bossRoot.Position + V(0, 2, 0)
	return workspace:Raycast(eye, r.Position - eye, ray) == nil
end
local function target()
	local best, bd = nil, math.huge
	for _, p in ipairs(Players:GetPlayers()) do
		local r = rootOf(p)
		if r and not p:GetAttribute("Hidden") and not p:GetAttribute("Safe") then
			local d = (flat(r.Position) - flat(bossRoot.Position)).Magnitude
			local loud = flat(r.AssemblyLinearVelocity).Magnitude > C.Player.Walk + 3
			if d < bd and ((d < C.Monster.See and sees(r)) or (loud and d < AI.hear)) then best, bd = p, d end
		end
	end
	return best, bd
end
local function stepTo(goal, speed) -- one short move toward the goal, false when there is no way
	local at = bossRoot.Position
	local path = Path:CreatePath({ AgentRadius = 2, AgentHeight = 8, AgentCanJump = false })
	local ok = pcall(function() path:ComputeAsync(V(at.X, 1, at.Z), V(goal.X, 1, goal.Z)) end)
	if not ok or path.Status ~= Enum.PathStatus.Success then return false end
	local left = speed * 0.5
	for _, w in ipairs(path:GetWaypoints()) do
		while AI.on do
			local pos = flat(bossRoot.Position)
			local d = flat(w.Position) - pos
			if d.Magnitude < 0.6 then break end
			if left <= 0 then return true end
			for _, dr in ipairs(doors) do if not dr.open and (flat(dr.pos) - pos).Magnitude < 6 then setDoor(dr, true) end end
			local step = math.min(d.Magnitude, speed * Run.Heartbeat:Wait())
			left -= step
			bossAt(pos + d.Unit * step, pos + d.Unit * 50)
		end
		if not AI.on then return true end
	end
	return true
end
local function eaten(plr)
	local lives = state:GetAttribute("Lives") - 1
	state:SetAttribute("Lives", math.max(0, lives))
	sound("Eat")
	net:FireClient(plr, "eaten")
	all("say", "", plr.DisplayName .. " got eaten.", 3)
	task.wait(1.6)
	if plr.Parent and lives > 0 then place(plr, S.Room + V(0, 3.5, 0), 1) end
end
-- He always dances before he eats. Break his line of sight, or get far enough away, before the music stops.
local function danceThenEat(near)
	state:SetAttribute("Dancing", true)
	bossAt(bossRoot.Position, near.Position)
	play("Dance")
	sound("Dance")
	task.wait(C.Monster.DanceTime)
	state:SetAttribute("Dancing", false)
	if not AI.on then return end
	play("Catch")
	local ate = false
	for _, p in ipairs(Players:GetPlayers()) do
		local r = rootOf(p)
		if r and not p:GetAttribute("Hidden") and not p:GetAttribute("Safe") and (flat(r.Position) - flat(bossRoot.Position)).Magnitude < C.Monster.EatRange and sees(r) then
			ate = true
			task.spawn(eaten, p)
		end
	end
	task.wait(1.2)
	play("Idle")
	task.wait(ate and C.Monster.Rest or C.Monster.Rest / 3)
end
local function brain()
	local i, last, lastTime = math.random(#C.Patrol), nil, 0
	while AI.on do
		local p, d = target()
		local r = p and rootOf(p)
		if r then
			last, lastTime = r.Position, os.clock()
			if d < C.Monster.DanceStart and sees(r) then
				danceThenEat(r)
			else
				play("Chase")
				if not stepTo(r.Position, (AI.frenzy and C.Monster.FrenzyChase or C.Monster.Chase) + AI.extra) then task.wait(0.3) end
			end
		elseif last and os.clock() - lastTime < 6 and (flat(last) - flat(bossRoot.Position)).Magnitude > 3 then
			play("Chase")
			if not stepTo(last, C.Monster.Chase) then last = nil end
		else
			last = nil
			play("Walk")
			if (flat(C.Patrol[i]) - flat(bossRoot.Position)).Magnitude < 3 then
				i = math.random(#C.Patrol)
				play("Idle")
				task.wait(1.5)
			elseif not stepTo(C.Patrol[i], C.Monster.Walk) then
				i = math.random(#C.Patrol)
				task.wait(0.3)
			end
		end
	end
end
local function wake(pos) bossAt(pos, pos + V(0, 0, 1)) AI.on = true task.spawn(brain) end
local function sleep() AI.on = false state:SetAttribute("Dancing", false) task.wait(0.6) end
local function dead() return state:GetAttribute("Lives") <= 0 end

---------------------------------------------------------------- chapters
local town
local function townLook(night)
	Lighting.ClockTime, Lighting.Brightness = night and 5.4 or 17.6, night and 0.6 or 2
	Lighting.Ambient, Lighting.OutdoorAmbient = Color3.fromRGB(90, 80, 95), night and Color3.fromRGB(60, 60, 95) or Color3.fromRGB(150, 120, 115)
	Lighting.FogEnd = 900
end
local function hotelLook()
	Lighting.ClockTime, Lighting.Brightness = 0, 0
	Lighting.Ambient, Lighting.OutdoorAmbient = Color3.fromRGB(16, 12, 14), Color3.new()
	Lighting.FogEnd = 170
end

local function chapterTown()
	chapter("Moving Day")
	townLook(false)
	town = require(SS.BuildTown)(C.TownOrigin)
	local o = C.TownOrigin
	family(o + V(-4, 0, -4), { "Poppy", "Milo", "Dad", "Mom" }, o + V(-4, 0, 20))
	put("Theo", o + V(-17, 0, 0), o + V(-4, 0, 0))
	movePlayers(o + V(-4, 0, 4))
	fade(false)
	say("Town")
	local loaded, boxes = 0, town.Boxes:GetChildren()
	objective("Load the car (0/" .. #boxes .. ")")
	for _, b in ipairs(boxes) do
		prompt(b, "Load", "Box", 0.4, function(_, p)
			p:Destroy()
			b.CanCollide = false
			b.CFrame = CFrame.new(o + b:GetAttribute("OnCar"))
			loaded += 1
			objective(`Load the car ({loaded}/{#boxes})`)
		end)
	end
	waitFor(function() return loaded >= #boxes end, 150)
	objective("")
	task.spawn(walk, "Theo", o + V(-10, 0, 2), 12)
	say("Packed")
	fade(true)
	all("card", "The drive")
	say("Drive")
end

local ready = false
local function enterHotel()
	hotelLook()
	if town then town.Parent = SS end -- it comes back at the end
	if not ready then ready = true setupHotel() end
end
local function chapterCheckIn()
	chapter("Check-In")
	enterHotel()
	remove("Theo")
	family(S.LobbyFamily, { "Milo", "Dad", "Mom", "Poppy" }, S.Desk)
	put("Vesper", S.Desk, S.LobbyFamily)
	movePlayers(S.Lobby)
	fade(false)
	for i, l in ipairs(C.Lines.CheckIn) do
		if l[1] == "Theo" and not cast.Theo then
			put("Theo", S.Lobby + V(8, 0, 2), S.LobbyFamily)
		end
		local t = 1.4 + #l[2] * 0.045
		all("say", l[1], l[2], t)
		task.wait(t + 0.15)
	end
	objective("Find Room 101")
	for i, n in ipairs({ "Dad", "Mom", "Milo", "Poppy", "Theo" }) do put(n, S.Room + V(i * 2.6 - 3, 0, (i % 2) * 3), S.Room + V(-20, 0, 0)) end
	waitFor(function()
		for _, p in ipairs(Players:GetPlayers()) do
			local r = rootOf(p)
			if r and (flat(r.Position) - S.Room).Magnitude < 16 then return true end
		end
		return false
	end, 120)
	objective("")
	say("Room")
	fade(true)
	say("Fine")
end

local function chapterMirror()
	chapter("Night 4")
	movePlayers(S.Room)
	for i, n in ipairs({ "Dad", "Mom", "Milo", "Theo" }) do put(n, S.Bed + V(i * 2.4 - 4, 0, (i % 2) * 3), S.Bath) end
	put("Poppy", S.Bath, S.Mirror)
	bossAt(S.BathMonster, S.Mirror) -- she sees his face in the mirror
	play("Dance")
	fade(false)
	scene("Mirror", 7) -- she looks up and he is dancing behind her
	play("Idle")
	bossAt(S.BathMonster, S.BathMonster + V(10, 0, 0)) -- but when she turns around, his back is to her
	put("Poppy", S.Bath, S.BathMonster)
	scared(true, "Poppy")
	scene("Neck", 5) -- his body stays still, only his neck turns, slowly, all the way round
	sound("Bell")
	all("fade", true, 0)
	bossHide()
	task.wait(0.7)
	all("fade", false, 0)
	sound("Scream")
	scene("Scream", 2.2)
	put("Poppy", S.Room + V(-6, 0, -4), S.Bed)
	walk("Poppy", S.Bed + V(-4, 0, 1), 15)
	say("AfterMirror")
	scared(false)
end

local function chapterMorning()
	enterHotel()
	chapter("He's Listening")
	family(S.LobbyFamily, { "Theo", "Milo", "Poppy", "Mom", "Dad" }, S.Lobby + V(0, 0, 10))
	remove("Vesper")
	movePlayers(S.Lobby)
	bossAt(S.Behind, S.LobbyFamily)
	play("Idle")
	fade(false)
	scene("Table", 0.1)
	say("Morning")
	scene("Behind", 4) -- the camera slides sideways and he is standing right behind them
	scared(true)
	say("Behind")
	sound("Bell")
	all("fade", true, 0)
	bossHide()
	task.wait(0.5)
	all("fade", false, 0.2)
	-- every way out is locked
	local tried, spots = 0, {}
	for _, m in ipairs(workspace.Hotel.Props:GetChildren()) do
		if m.Name == "ElevatorDoors" then table.insert(spots, { m.PrimaryPart, "Lift" }) end
		if m.Name == "Window" and #spots < 6 and m.PrimaryPart.Position.Z > -20 then table.insert(spots, { m.PrimaryPart, "Window" }) end
	end
	local need = math.min(3, #spots)
	objective(`Try every way out (0/{need})`)
	local list = {}
	for _, s in ipairs(spots) do
		table.insert(list, prompt(s[1], "Try to open", s[2], 0.5, function(_, p)
			p:Destroy()
			tried += 1
			all("say", "", "It won't open.", 1.5)
			objective(`Try every way out ({math.min(tried, need)}/{need})`)
		end))
	end
	waitFor(function() return tried >= need end, 150)
	for _, p in ipairs(list) do if p.Parent then p:Destroy() end end
	objective("")
	fade(true, 0.5)
	movePlayers(S.Lobby)
	put("Vesper", S.Desk, S.LobbyFamily)
	scared(false)
	fade(false, 0.5)
	say("Locked")
	say("Vesper")
end

local function eatTheo()
	sleep()
	fade(true, 0.4)
	put("Theo", S.Junction + V(0, 0, 9), S.Junction)
	put("Milo", S.Junction + V(-2, 0, 24), S.Junction)
	bossAt(S.Junction + V(0, 0, -4), S.Junction + V(0, 0, 9))
	play("Dance")
	sound("Dance")
	fade(false, 0.4)
	all("scene", "Theo", 14)
	say("TheoBefore")
	play("Catch")
	task.wait(0.35)
	sound("Eat")
	all("fade", true, 0)
	remove("Theo")
	task.wait(1.5)
	put("Milo", S.LobbyFamily, S.Lobby)
	all("scene", "End", 0)
	all("fade", false, 0.8)
	say("TheoAfter")
end

local found, pieces = {}, 0
local pieceModels = {}
local function hunt(goal) -- find bell pieces until the team has this many; false when everybody is dead
	chapter("Five Pieces")
	enterHotel()
	family(S.LobbyFamily, { "Poppy", "Milo", "Mom", "Dad" }, S.Lobby)
	remove("Theo")
	local function update() objective(`Find the bell pieces ({pieces}/{goal}). When he dances, get out of his sight!`) end
	if not next(pieceModels) then
		for _, m in ipairs(Tags:GetTagged("Hotel_pickup")) do if C.PieceInfo[m.Name] then pieceModels[m.Name] = m end end
	end
	local prompts = {}
	for name, m in pairs(pieceModels) do
		if not found[name] then
			local info = C.PieceInfo[name]
			table.insert(prompts, prompt(m.PrimaryPart, "Take", info[1], 0.6, function()
				if found[name] or pieces >= goal then return end
				found[name] = true
				pieces += 1
				m.Parent = SS
				all("say", "", info[1] .. ". " .. info[2], 4)
				update()
			end))
		end
	end
	update()
	all("hint", state:GetAttribute("Vote1") == "A" and pieces == 0 and "The mirror said 103. Shift = sprint, but he hears it." or "Shift = sprint, but he hears it. Hide in wardrobes and under beds.")
	wake(C.Patrol[5])
	while pieces < goal and not dead() do task.wait(0.25) end
	for _, p in ipairs(prompts) do p:Destroy() end
	objective("")
	return not dead()
end
local function rebuild()
	objective("Bring the pieces to the bell in the lobby")
	local placed = false
	local p = prompt(Tags:GetTagged("Hotel_goal")[1].PrimaryPart, "Rebuild the bell", "Master Bell", 2, function() placed = true end)
	waitFor(function() return placed or dead() end)
	p:Destroy()
	return not dead()
end

local function chapterRing()
	chapter("Last Dance")
	sleep()
	bossHide()
	objective("")
	family(S.LobbyFamily, { "Poppy", "Milo", "Mom", "Dad" }, S.Pedestal)
	say("Built")
	sound("Bell")
	for _, l in ipairs(Tags:GetTagged("HotelLight")) do l.Enabled = l.Parent.Position.Z > 0 end -- only the lobby stays lit
	movePlayers(S.Lobby)
	bossAt(S.Behind, S.LobbyFamily)
	play("Dance")
	sound("Dance")
	put("Dad", S.Behind + V(0, 0, 8), S.Behind)
	scared(true)
	all("scene", "Dad", 12)
	cast.Dad:SetAttribute("Dance", true) -- he dances back, so the monster has to keep dancing
	say("Dad")
	all("scene", "End", 0)
	-- the lift works now
	for _, m in ipairs(workspace.Hotel.Props:GetChildren()) do
		if m.Name == "ElevatorDoors" and not m:GetAttribute("broken") then
			for _, q in ipairs(m:GetChildren()) do if q:IsA("BasePart") then q.CanCollide = false q.Transparency = 1 end end
		end
	end
	task.spawn(function() walk("Mom", S.Lift + V(2, 0, 0), 13) end)
	task.spawn(function() walk("Poppy", S.Lift + V(-2, 0, 0), 12) end)
	task.spawn(function() walk("Milo", S.Lift + V(0, 0, 2), 13) end)
	local function inLift(pl)
		local r = rootOf(pl)
		return r and math.abs(r.Position.X - S.Lift.X) < 5.5 and r.Position.Z > 49.5
	end
	local left = 25
	local function done()
		local list = Players:GetPlayers()
		for _, pl in ipairs(list) do if not inLift(pl) then return false end end
		return #list > 0
	end
	while left > 0 and not done() do
		objective(`GET IN THE LIFT! {math.ceil(left)}`)
		if left < 12 and cast.Dad then -- the music stops
			sound("Eat")
			remove("Dad")
			AI.frenzy = true
			wake(S.Behind)
		end
		left -= task.wait(0.5)
	end
	sleep()
	remove("Dad")
	local out = 0
	for _, pl in ipairs(Players:GetPlayers()) do
		local ok = inLift(pl) and true or false
		pl:SetAttribute("Escaped", ok)
		if ok then out += 1 else net:FireClient(pl, "eaten") end
	end
	bossHide()
	objective("")
	fade(true)
	if out == 0 or dead() then return false end
	say("Lift")
	return true
end

local function chapterHome()
	chapter("Home")
	townLook(true)
	if not town then town = require(SS.BuildTown)(C.TownOrigin) end
	town.Parent = workspace
	town.Boxes:Destroy()
	local o = C.TownOrigin
	family(o + V(0, 0, -3), { "Milo", "Mom", "Poppy" }, o + V(0, 0, -20))
	movePlayers(o + V(0, 0, 3))
	town.HomeDoor.Transparency = 1
	town.HomeDoor.CanCollide = false
	local dad = put("Dad", o + V(0, 0.6, -13.6), o)
	giveHat(dad)
	scared(false)
	all("scene", "Home", 60)
	fade(false, 2)
	say("Home")
	if vote(3) == "A" then
		all("scene", "Door", 30)
		scared(true, "Poppy")
		dad:SetAttribute("Neck", true) -- his neck turns like the Bellhop's
		say("Vote3A")
		dad:SetAttribute("Dance", true) -- and he always dances before he eats
		sound("Dance")
		task.wait(3.5)
	else
		fade(true, 0.5)
		for i, n in ipairs({ "Mom", "Milo", "Poppy" }) do remove(n) end
		put("Dad", o + V(12.2, -0.2, 3), o + V(0, 0, 3))
		cast.Dad:SetAttribute("Dance", true)
		all("scene", "Car", 30)
		fade(false, 0.5)
		say("Vote3B")
	end
	sound("Bell")
	all("fade", true, 0)
	task.wait(1.2)
	all("card", "TO BE CONTINUED")
end

local function partOne() -- the town, the hotel, the mirror
	part(1, "THE MIRROR")
	chapterTown()
	chapterCheckIn()
	chapterMirror()
	local pick = vote(1)
	if pick == "A" then AI.hear += 8 else state:SetAttribute("Lives", state:GetAttribute("Lives") + 1) end -- A: a clue, but he knows you now. B: an extra life.
	say("Vote1" .. pick)
	fade(true)
end
local function partTwo() -- he's listening, everything is locked, and Theo
	part(2, "HE DANCES FIRST")
	chapterMorning()
	if not hunt(2) then return false end
	eatTheo()
	local pick = vote(2)
	if pick == "A" then state:SetAttribute("Camera", true) AI.extra += 1 else AI.hear -= 10 end -- A: see him through walls, but he's faster. B: he hears less.
	say("Vote2" .. pick)
	fade(true)
	return true
end
local function partThree() -- the bell, Dad's last dance, and home
	part(3, "LAST DANCE")
	enterHotel()
	pieces = math.max(pieces, 2)
	for _, name in ipairs({ "Part1_Base", "Part4_Spring" }) do -- only when testing from part 3
		local have = 0
		for _ in pairs(found) do have += 1 end
		if have < 2 then found[name] = true end
	end
	movePlayers(S.Lobby)
	fade(false)
	if not hunt(5) or not rebuild() or not chapterRing() then return false end
	chapterHome()
	return true
end

local function start()
	fade(true, 0)
	while #Players:GetPlayers() == 0 do task.wait(0.2) end
	all("card", C.Title)
	task.wait(C.WaitForPlayers)
	if C.StartPart <= 1 then partOne() end
	local won = C.StartPart > 2 or partTwo()
	if won then won = partThree() end
	if not won then
		sleep()
		bossHide()
		objective("")
		fade(true)
		say("LostAll")
		all("card", "NOBODY CHECKED OUT")
	end
	state:SetAttribute("Ending", won and state:GetAttribute("Vote3") or "Lost")
	objective("")
end

local function onPlayer(plr)
	local function onChar()
		task.wait(0.2)
		plr:SetAttribute("Hidden", false)
		place(plr, spawnAt, 1)
	end
	plr.CharacterAdded:Connect(onChar)
	if plr.Character then task.spawn(onChar) end
end
Players.PlayerAdded:Connect(onPlayer)
for _, p in ipairs(Players:GetPlayers()) do onPlayer(p) end
task.spawn(start)
