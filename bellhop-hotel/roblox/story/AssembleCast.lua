-- AssembleCast (ModuleScript in ServerStorage). Run once from the command bar after importing export/Cast.glb as Workspace.Cast:
--   require(game.ServerStorage.AssembleCast)()
-- Makes ServerStorage.StoryCast with six jointed characters that StoryServer uses.
return function()
	local data = require(script.Parent.CastLayout)
	local src = workspace:FindFirstChild("Cast") or error("Import Cast.glb into Workspace and name it Cast")
	assert(not game.ServerStorage:FindFirstChild("StoryCast"), "ServerStorage.StoryCast already exists. Delete it first.")
	local function find(n)
		local p = src:FindFirstChild(n, true)
		while p and not p:IsA("BasePart") do p = p:FindFirstChildWhichIsA("BasePart", true) end
		return p or error("Cast is missing '" .. n .. "'. Re-import without merging meshes.")
	end
	local a, b = find("Marker_A"), find("Marker_B")
	local d = b.Position - a.Position
	local scale = d.Magnitude / 40
	local turn = CFrame.Angles(0, math.atan2(-d.Z, d.X), 0)
	local out = Instance.new("Folder")
	out.Name = "StoryCast"
	for name, c in pairs(data) do
		local m = Instance.new("Model")
		m.Name = name
		local root = Instance.new("Part")
		root.Name, root.Size, root.Transparency, root.CanCollide, root.Anchored = "HumanoidRootPart", Vector3.new(2, 2, 1) * c.scale, 1, false, true
		root.CFrame = CFrame.new(0, 3 * c.scale, 0)
		root.Parent = m
		local parts = {}
		for limb, e in pairs(c.limbs) do -- e = centre x,y,z then joint x,y,z, both from the feet, facing +Z
			local p = find(name .. "_" .. limb):Clone()
			p.Name, p.Size, p.Anchored, p.CanCollide, p.Massless = limb, p.Size / scale, false, false, true
			p.CFrame = CFrame.Angles(0, math.pi, 0) * CFrame.new(e[1], e[2], e[3]) * turn:ToObjectSpace(find(name .. "_" .. limb).CFrame).Rotation
			p.Parent = m
			parts[limb] = p
		end
		for limb, p in pairs(parts) do
			local e = c.limbs[limb]
			local host = limb == "Torso" and root or limb == "HeadScared" and parts.Head or parts.Torso
			if limb == "HeadScared" then p.Transparency = 1 end -- StoryServer swaps the two heads
			local joint = CFrame.Angles(0, math.pi, 0) * CFrame.new(e[4], e[5], e[6]) * CFrame.Angles(0, math.pi, 0)
			local j = Instance.new("Motor6D")
			j.Name, j.Part0, j.Part1 = limb, host, p
			j.C0, j.C1 = host.CFrame:ToObjectSpace(joint), p.CFrame:ToObjectSpace(joint)
			j.Parent = host
		end
		m.PrimaryPart = root
		m:SetAttribute("Feet", 3 * c.scale)
		m.Parent = out
	end
	out.Parent = game.ServerStorage
	src.Parent = game.ServerStorage
	print("Cast ready:", #out:GetChildren(), "characters")
	return out
end
