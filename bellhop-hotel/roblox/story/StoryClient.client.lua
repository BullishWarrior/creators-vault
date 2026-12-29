-- StoryClient (LocalScript in StarterPlayerScripts). Subtitles, cutscene cameras, the mirror, sprinting and character movement.
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local Input = game:GetService("UserInputService")
local Tween = game:GetService("TweenService")
local SoundS = game:GetService("SoundService")
local C = require(RS:WaitForChild("StoryConfig"))
local net = RS:WaitForChild("StoryEvent")
local state = RS:WaitForChild("StoryState")
local me = Players.LocalPlayer
local cam = workspace.CurrentCamera
local S, V = C.Spots, Vector3.new

---------------------------------------------------------------- screen
local gui = Instance.new("ScreenGui")
gui.Name, gui.ResetOnSpawn, gui.IgnoreGuiInset, gui.DisplayOrder = "StoryGui", false, true, 20
gui.Parent = me:WaitForChild("PlayerGui")
local function label(pos, size, text, z)
	local l = Instance.new("TextLabel")
	l.AnchorPoint, l.Position, l.Size = Vector2.new(0.5, 0.5), pos, size
	l.BackgroundTransparency, l.TextColor3, l.Font = 1, Color3.new(1, 1, 1), Enum.Font.GothamBold
	l.TextScaled, l.RichText, l.Text, l.ZIndex = true, false, "", z or 5
	local lim = Instance.new("UITextSizeConstraint")
	lim.MaxTextSize = text
	lim.Parent = l
	local st = Instance.new("UIStroke")
	st.Thickness, st.Transparency = 2, 0.2
	st.Parent = l
	l.Parent = gui
	return l
end
local black = Instance.new("Frame")
black.Size, black.BackgroundColor3, black.BorderSizePixel, black.ZIndex = UDim2.fromScale(1, 1), Color3.new(), 0, 3
black.Parent = gui
local who = label(UDim2.fromScale(0.5, 0.77), UDim2.fromScale(0.8, 0.045), 24)
local line = label(UDim2.fromScale(0.5, 0.835), UDim2.fromScale(0.8, 0.085), 28)
local goal = label(UDim2.fromScale(0.5, 0.09), UDim2.fromScale(0.7, 0.05), 24)
local lives = label(UDim2.fromScale(0.5, 0.135), UDim2.fromScale(0.4, 0.035), 20)
local warn = label(UDim2.fromScale(0.5, 0.28), UDim2.fromScale(0.8, 0.1), 54)
local card = label(UDim2.fromScale(0.5, 0.45), UDim2.fromScale(0.85, 0.16), 80, 8)
warn.TextColor3 = C.Colors.Bellhop
local sayId, cardId = 0, 0
local function say(name, text, t)
	sayId += 1
	local id = sayId
	who.Text, line.Text = name, text
	who.TextColor3 = C.Colors[name] or Color3.new(1, 1, 1)
	task.delay(t, function() if sayId == id then who.Text, line.Text = "", "" end end)
end
local function showCard(text)
	cardId += 1
	local id = cardId
	card.Text = text
	task.delay(4, function() if cardId == id and text ~= "TO BE CONTINUED" and text ~= "NOBODY CHECKED OUT" then card.Text = "" end end)
end
local function refresh()
	goal.Text = state:GetAttribute("Objective") or ""
	local n = state:GetAttribute("Lives") or 0
	lives.Text = goal.Text:find("pieces") and ("Lives: " .. n) or ""
	warn.Text = state:GetAttribute("Dancing") and "HE'S DANCING. HIDE!" or ""
end
state.AttributeChanged:Connect(refresh)
state:GetAttributeChangedSignal("Chapter"):Connect(function() showCard(state:GetAttribute("Chapter")) end)
refresh()
local function camera() -- Theo's camera shows the Bellhop through walls
	local boss = workspace:FindFirstChild("StoryBellhop")
	if state:GetAttribute("Camera") and boss and not boss:FindFirstChild("Seen") then
		local h = Instance.new("Highlight")
		h.Name, h.FillTransparency, h.OutlineColor, h.FillColor = "Seen", 0.8, Color3.fromRGB(255, 60, 50), Color3.fromRGB(255, 60, 50)
		h.Parent = boss
	end
end
state:GetAttributeChangedSignal("Camera"):Connect(camera)
camera()

---------------------------------------------------------------- cutscene cameras: a list of {time, from, look at}
local shotId = 0
local function endShot()
	shotId += 1
	cam.CameraType = Enum.CameraType.Custom
	cam.FieldOfView = 70
end
local function shot(keys, seconds, fov, shake)
	shotId += 1
	local id, t = shotId, 0
	cam.CameraType = Enum.CameraType.Scriptable
	cam.FieldOfView = fov or 60
	task.spawn(function()
		while shotId == id and t < seconds do
			local a, b = keys[1], keys[#keys]
			for i = 1, #keys - 1 do if t >= keys[i][1] and t <= keys[i + 1][1] then a, b = keys[i], keys[i + 1] end end
			local u = b[1] > a[1] and math.clamp((t - a[1]) / (b[1] - a[1]), 0, 1) or 1
			u = u * u * (3 - 2 * u)
			local at = a[2]:Lerp(b[2], u)
			if shake then at += V(math.noise(t * 14, 1), math.noise(t * 14, 5), 0) * shake end
			cam.CFrame = CFrame.lookAt(at, a[3]:Lerp(b[3], u))
			t += Run.RenderStepped:Wait()
		end
		if shotId == id then endShot() end
	end)
end

---------------------------------------------------------------- the mirror: a second view of the bathroom drawn on the glass
local function mirror(seconds)
	local glass = Instance.new("Part")
	glass.Anchored, glass.CanCollide, glass.CanQuery = true, false, false
	glass.Size, glass.Transparency = V(2.2, 3, 0.05), 1
	glass.CFrame = CFrame.lookAt(S.Mirror + V(0.18, 0.1, 0), S.Mirror + V(10, 0.1, 0)) -- front faces the room
	glass.Parent = workspace
	local sg = Instance.new("SurfaceGui")
	sg.Face, sg.SizingMode, sg.PixelsPerStud, sg.LightInfluence = Enum.NormalId.Front, Enum.SurfaceGuiSizingMode.PixelsPerStud, 110, 0
	sg.Adornee = glass
	sg.Parent = gui.Parent
	local vf = Instance.new("ViewportFrame")
	vf.Size, vf.BackgroundColor3 = UDim2.fromScale(1, 1), Color3.fromRGB(28, 40, 36)
	vf.Ambient, vf.LightColor = Color3.fromRGB(120, 130, 120), Color3.fromRGB(210, 235, 215)
	vf.Parent = sg
	local world = Instance.new("WorldModel")
	world.Parent = vf
	local vc = Instance.new("Camera")
	vc.Parent = vf
	vf.CurrentCamera = vc
	-- the wall behind them
	local wall = Instance.new("Part")
	wall.Anchored, wall.Size, wall.Color = true, V(1, 16, 40), Color3.fromRGB(120, 150, 138)
	wall.CFrame = CFrame.new(-59, 7, S.Mirror.Z)
	wall.Parent = world
	local boss = workspace:FindFirstChild("StoryBellhop")
	local fam = workspace:FindFirstChild("Family")
	local poppy = fam and fam:FindFirstChild("Poppy")
	for _, m in ipairs({ boss, poppy }) do
		local c = m:Clone()
		c.Parent = world
		if m == boss and C.Anim.Dance ~= "" then
			local animator = c:FindFirstChildWhichIsA("Animator", true)
			local a = Instance.new("Animation")
			a.AnimationId = C.Anim.Dance
			local tr = animator:LoadAnimation(a)
			tr.Looped = true
			tr:Play(0)
		end
	end
	local stop = os.clock() + seconds
	while os.clock() < stop do
		-- look from the player's camera, reflected through the glass
		local e, m = cam.CFrame.Position, glass.Position
		local eye = V(2 * m.X - e.X, e.Y, e.Z)
		vc.CFrame = CFrame.lookAt(eye, m)
		vc.FieldOfView = math.clamp(math.deg(2 * math.atan(1.5 / math.max(0.5, (eye - m).Magnitude))), 1, 100)
		Run.RenderStepped:Wait()
	end
	sg:Destroy()
	glass:Destroy()
end

---------------------------------------------------------------- the Bellhop's neck
local neckTurn = nil -- angle, set while the Neck scene runs
Run.Stepped:Connect(function()
	if not neckTurn then return end
	local boss = workspace:FindFirstChild("StoryBellhop")
	local bone = boss and boss:FindFirstChild("Head", true)
	if bone and bone:IsA("Bone") then
		bone.Transform = CFrame.fromAxisAngle(bone.WorldCFrame:VectorToObjectSpace(Vector3.yAxis), neckTurn)
	end
end)

local scenes = {}
function scenes.Mirror(t)
	task.spawn(mirror, t)
	shot({ { 0, V(-63.6, 5.2, -29.6), V(-71, 4.6, -31.4) }, { t, V(-65.4, 5.4, -30.2), V(-71, 6.4, -31.2) } }, t + 0.3, 62)
end
function scenes.Neck(t)
	shot({ { 0, V(-69.6, 4.2, -30.4), V(-62, 6.4, -32.6) }, { t, V(-67.4, 5.6, -31), V(-62, 7.8, -32.6) } }, t + 0.5, 58, 0.06)
	local start = os.clock()
	while os.clock() - start < t do
		local u = math.clamp((os.clock() - start - 0.8) / (t - 1.6), 0, 1)
		neckTurn = u * u * (3 - 2 * u) * math.rad(178)
		Run.Heartbeat:Wait()
	end
	neckTurn = nil
end
function scenes.Scream(t) shot({ { 0, V(-63, 4, -32), V(-67.6, 3.2, -31.6) }, { t, V(-65, 3.7, -31.8), V(-67.6, 3.1, -31.6) } }, t, 55, 0.5) end
function scenes.Table() shot({ { 0, V(-4, 4.6, 44), V(-4, 3.4, 30) }, { 24, V(-4, 4.4, 41), V(-4, 3.4, 30) } }, 40, 50) end
function scenes.Behind(t) shot({ { 0, V(-4, 4.4, 41), V(-4, 3.4, 30) }, { t * 0.7, V(8, 5.4, 39), V(0, 6.6, 6) }, { 16, V(7, 5.2, 36), V(1, 7, 4) } }, t + 9, 45) end
function scenes.Theo(t) shot({ { 0, S.Junction + V(3.6, 5, 18), S.Junction + V(0, 5, 0) }, { t, S.Junction + V(2.4, 4.4, 13), S.Junction + V(0, 7, -4) } }, t + 6, 58) end
function scenes.Dad(t) shot({ { 0, S.Behind + V(9, 5, 14), S.Behind + V(0, 5, 4) }, { t, S.Behind + V(6, 4.5, 11), S.Behind + V(0, 6, 2) } }, t + 8, 58) end
function scenes.Home()
	local o = C.TownOrigin
	shot({ { 0, o + V(5, 6, 9), o + V(0, 4, -10) }, { 16, o + V(1.5, 4.6, -3), o + V(0, 4, -14) }, { 26, o + V(0, 5, -8.5), o + V(0, 5.2, -14) } }, 90, 55)
end
function scenes.Door() local o = C.TownOrigin shot({ { 0, o + V(1.5, 4.6, -3), o + V(0, 4, -14) }, { 8, o + V(0, 5, -9), o + V(0, 5.2, -14) } }, 30, 50) end
function scenes.Car() local o = C.TownOrigin shot({ { 0, o + V(3, 4.6, 3), o + V(12, 4.2, 3) }, { 9, o + V(6.4, 4.4, 3), o + V(12, 4.6, 3) } }, 30, 50, 0.05) end
function scenes.End() endShot() end

---------------------------------------------------------------- the vote at the end of each part
local box = Instance.new("Frame")
box.AnchorPoint, box.Position, box.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.52), UDim2.fromScale(0.8, 0.42)
box.BackgroundTransparency, box.Visible = 1, false
box.Parent = gui
local ask = label(UDim2.fromScale(0.5, 0.18), UDim2.fromScale(1, 0.3), 40, 9)
local clock = label(UDim2.fromScale(0.5, 0.95), UDim2.fromScale(0.3, 0.1), 26, 9)
ask.Parent, clock.Parent = box, box
local buttons, voteId = {}, 0
for i, k in ipairs({ "A", "B" }) do
	local b = Instance.new("TextButton")
	b.AnchorPoint, b.Position, b.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(i == 1 and 0.27 or 0.73, 0.62), UDim2.fromScale(0.42, 0.36)
	b.BackgroundColor3, b.TextColor3 = i == 1 and Color3.fromRGB(165, 32, 38) or Color3.fromRGB(28, 104, 84), Color3.new(1, 1, 1)
	b.Font, b.TextScaled, b.TextWrapped, b.ZIndex = Enum.Font.GothamBold, true, true, 9
	local lim = Instance.new("UITextSizeConstraint")
	lim.MaxTextSize = 34
	lim.Parent = b
	local round = Instance.new("UICorner")
	round.CornerRadius = UDim.new(0, 14)
	round.Parent = b
	local edge = Instance.new("UIStroke")
	edge.ApplyStrokeMode, edge.Thickness, edge.Color, edge.Name = Enum.ApplyStrokeMode.Border, 0, Color3.new(1, 1, 1), "Edge"
	edge.Parent = b
	b.Activated:Connect(function()
		net:FireServer("vote", k)
		for n, o in pairs(buttons) do o.Edge.Thickness = n == k and 5 or 0 end
	end)
	b.Parent = box
	buttons[k] = b
end

local on = {}
function on.vote(question, a, b, t)
	voteId += 1
	local id = voteId
	ask.Text = question
	for k, text in pairs({ A = a, B = b }) do buttons[k].Text, buttons[k].Edge.Thickness, buttons[k].BackgroundTransparency = text, 0, 0 end
	buttons.A:SetAttribute("Text", a)
	buttons.B:SetAttribute("Text", b)
	box.Visible = true
	for left = t, 0, -1 do
		if voteId ~= id then return end
		clock.Text = tostring(left)
		task.wait(1)
	end
end
function on.tally(a, b)
	buttons.A.Text = buttons.A:GetAttribute("Text") .. " (" .. a .. ")"
	buttons.B.Text = buttons.B:GetAttribute("Text") .. " (" .. b .. ")"
end
function on.voted(pick)
	voteId += 1
	clock.Text = ""
	buttons[pick == "A" and "B" or "A"].BackgroundTransparency = 0.75
	task.wait(1.4)
	box.Visible = false
end
function on.say(...) say(...) end
function on.card(text) showCard(text) end
function on.hint(text) say("", text, 6) end
function on.fade(dark, t) Tween:Create(black, TweenInfo.new(t), { BackgroundTransparency = dark and 0 or 1 }):Play() end
function on.scene(name, t) if scenes[name] then scenes[name](t) end end
function on.sound(id)
	local s = Instance.new("Sound")
	s.SoundId, s.Volume = id, 0.8
	s.Parent = SoundS
	s.Ended:Once(function() s:Destroy() end)
	s:Play()
end
function on.eaten()
	black.BackgroundTransparency = 0
	showCard("YOU GOT EATEN")
	task.wait(2.2)
	Tween:Create(black, TweenInfo.new(0.8), { BackgroundTransparency = 1 }):Play()
end
net.OnClientEvent:Connect(function(kind, ...) if on[kind] then on[kind](...) end end)

---------------------------------------------------------------- sprint, and being slowed by the dance
local sprint = false
Input.InputBegan:Connect(function(i, typed) if not typed and i.KeyCode == Enum.KeyCode.LeftShift then sprint = true end end)
Input.InputEnded:Connect(function(i) if i.KeyCode == Enum.KeyCode.LeftShift then sprint = false end end)
if Input.TouchEnabled then
	local b = Instance.new("TextButton")
	b.AnchorPoint, b.Position, b.Size = Vector2.new(1, 1), UDim2.new(1, -20, 1, -150), UDim2.fromOffset(80, 80)
	b.Text, b.Font, b.TextSize = "RUN", Enum.Font.GothamBold, 22
	b.BackgroundColor3, b.TextColor3 = Color3.fromRGB(150, 30, 35), Color3.new(1, 1, 1)
	local round = Instance.new("UICorner")
	round.CornerRadius = UDim.new(1, 0)
	round.Parent = b
	b.Activated:Connect(function() sprint = not sprint b.Text = sprint and "WALK" or "RUN" end)
	b.Parent = gui
end

---------------------------------------------------------------- family animation
local function swing(m, t)
	local torso = m:FindFirstChild("Torso")
	if not torso then return end
	local w, d = m:GetAttribute("Walking"), m:GetAttribute("Dance")
	local s = w and math.sin(t * 9) * 0.7 or math.sin(t * 1.6) * 0.03
	local arm = d and math.sin(t * 7.5) or 0
	for name, a in pairs({ LeftLeg = s, RightLeg = -s, LeftArm = -s, RightArm = s }) do
		local j = torso:FindFirstChild(name)
		if j then
			local side = name:find("Left") and -1 or 1
			if d and name:find("Arm") then j.Transform = CFrame.Angles(math.rad(70) + arm * side * 0.6, 0, arm * 0.5)
			elseif d then j.Transform = CFrame.Angles(arm * side * 0.25, 0, 0)
			else j.Transform = CFrame.Angles(a, 0, 0) end
		end
	end
	local head = torso:FindFirstChild("Head")
	if head and m:GetAttribute("Neck") then
		local since = m:GetAttribute("NeckStart") or t
		m:SetAttribute("NeckStart", since)
		head.Transform = CFrame.Angles(0, math.clamp((t - since) / 3, 0, 1) * math.pi * 2, 0)
	end
end
Run.Stepped:Connect(function(t)
	local fam = workspace:FindFirstChild("Family")
	if fam then for _, m in ipairs(fam:GetChildren()) do swing(m, t) end end
	local hum = me.Character and me.Character:FindFirstChildOfClass("Humanoid")
	if hum then
		local boss, r = workspace:FindFirstChild("StoryBellhop"), me.Character:FindFirstChild("HumanoidRootPart")
		local close = state:GetAttribute("Dancing") and boss and r and (boss:GetPivot().Position - r.Position).Magnitude < 25
		hum.WalkSpeed = close and C.Player.Dance or sprint and C.Player.Sprint or C.Player.Walk
	end
end)
