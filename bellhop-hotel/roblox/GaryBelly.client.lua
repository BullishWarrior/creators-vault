-- GaryBelly: makes Gary's belly jiggle. Put this LocalScript in StarterPlayerScripts and give Gary's model the tag "Gary".
-- His model needs a Motor6D called "BellyJoint" (Part0 = Torso, Part1 = Belly). It also works while he ragdolls.
local RunService = game:GetService("RunService")
local CollectionService = game:GetService("CollectionService")

local STIFF = 260                          -- lower = slower, sloppier belly
local DAMP = 6.5                           -- lower = it keeps wobbling for longer
local LIMIT = Vector3.new(0.20, 0.24, 0.16) -- furthest it may move, in studs, for a Gary about 5 studs tall
local STEP = 1 / 240

local bellies = {}

local function soft(x, limit)
	return limit * math.tanh(x / limit)
end

local function add(model)
	local joint = model:FindFirstChild("BellyJoint", true) or model:WaitForChild("BellyJoint", 10)
	if joint and joint:IsA("Motor6D") and joint.Part0 and joint.Part1 then
		-- which way is he facing? the belly always sticks out of the front
		local z = joint.Part0.CFrame:PointToObjectSpace(joint.Part1.Position).Z
		bellies[model] = { joint = joint, rest = joint.C0, front = z > 0 and -1 or 1 }
	else
		warn("GaryBelly: no BellyJoint found in " .. model:GetFullName())
	end
end

local function remove(model)
	bellies[model] = nil
end

CollectionService:GetInstanceAddedSignal("Gary"):Connect(add)
CollectionService:GetInstanceRemovedSignal("Gary"):Connect(remove)
for _, model in ipairs(CollectionService:GetTagged("Gary")) do
	task.spawn(add, model)
end

RunService.PreRender:Connect(function(dt)
	for model, b in pairs(bellies) do
		local torso = b.joint.Part0
		if torso and b.joint.Parent then
			local target = (torso.CFrame * b.rest).Position
			if not b.pos or (target - b.last).Magnitude > 8 then -- first frame, or he was teleported
				b.pos, b.last, b.vel = target, target, Vector3.zero
			end
			dt = math.min(dt, 0.1)
			local steps = math.max(1, math.ceil(dt / STEP))
			local h = dt / steps
			local move = (target - b.last) / steps
			for _ = 1, steps do
				b.last = b.last + move
				b.vel = b.vel + ((b.last - b.pos) * STIFF - (b.vel - move / math.max(h, 1e-5)) * DAMP) * h
				b.pos = b.pos + b.vel * h
			end
			b.last = target
			local off = torso.CFrame:VectorToObjectSpace(b.pos - target)
			local x, y, z = soft(off.X, LIMIT.X), soft(off.Y, LIMIT.Y), soft(off.Z, LIMIT.Z)
			b.joint.C0 = CFrame.new(x, y, z) * b.rest * CFrame.Angles(b.front * y * 1.1 - z * 0.5, 0, x * 0.8)
		end
	end
end)
