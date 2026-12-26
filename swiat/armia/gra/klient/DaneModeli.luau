--!nocheck
-- Wygenerowane: narzedzia/eksport.py. Nie edytować ręcznie.
-- cz: część = { nazwa siatki, środek względem kości x y z, rozmiar x y z }; kosci: { rodzic, x, y, z }; rest: inna pozycja stawu niż w szkielecie
return {
	koty = {
		hero = {
			cz = { LowerTorso = { "k_hero_LowerTorso", 0, 0.15, -0.017, 1.44, 0.74, 1.153 }, UpperTorso = { "k_hero_UpperTorso", -0.005, 0.335, 0.16, 1.45, 1.27, 1.865 }, Head = { "k_hero_Head", 0, 1.039, -0.058, 2.48, 2.078, 1.645 }, LeftUpperArm = { "k_hero_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, LeftLowerArm = { "k_hero_LeftLowerArm", 0, -0.292, -0.01, 0.5, 0.895, 0.52 }, RightUpperArm = { "k_hero_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, RightLowerArm = { "k_hero_LeftLowerArm", 0, -0.292, -0.01, 0.5, 0.895, 0.52 }, LeftUpperLeg = { "k_hero_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, LeftLowerLeg = { "k_hero_LeftLowerLeg", 0, -0.185, -0.16, 0.56, 0.53, 0.9 }, RightUpperLeg = { "k_hero_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, RightLowerLeg = { "k_hero_LeftLowerLeg", 0, -0.185, -0.16, 0.56, 0.53, 0.9 }, Tail = { "k_hero_Tail", -0.32, -0.023, 0.27, 0.832, 0.285, 0.745 }, TailTip = { "k_hero_TailTip", -0.153, 0.524, 0, 0.579, 1.275, 0.34 }, OkoL = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 }, OkoP = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 } },
		},
		box = {
			cz = { UpperTorso = { "k_box_UpperTorso", 0, 0.251, 0, 4.074, 2.412, 4.3 }, Head = { "k_box_Head", 0, 1.039, -0.058, 2.48, 2.078, 1.645 }, LeftUpperArm = { "k_box_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, LeftLowerArm = { "k_box_LeftLowerArm", 0, -0.292, -0.01, 0.5, 0.895, 0.52 }, RightUpperArm = { "k_box_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, RightLowerArm = { "k_box_LeftLowerArm", 0, -0.292, -0.01, 0.5, 0.895, 0.52 }, LeftUpperLeg = { "k_box_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, LeftLowerLeg = { "k_box_LeftLowerLeg", 0, -0.185, -0.16, 0.56, 0.53, 0.9 }, RightUpperLeg = { "k_box_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, RightLowerLeg = { "k_box_LeftLowerLeg", 0, -0.185, -0.16, 0.56, 0.53, 0.9 }, Tail = { "k_box_Tail", -0.32, -0.023, 0.27, 0.832, 0.285, 0.745 }, TailTip = { "k_box_TailTip", -0.153, 0.524, 0, 0.579, 1.275, 0.34 }, OkoL = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 }, OkoP = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 } },
			rest = { UpperTorso = { -0, 0.59, -0 }, Head = { -0, 1.12, -0 }, LeftUpperArm = { -1.36, 0.71, -0 }, RightUpperArm = { 1.36, 0.71, -0 }, LeftUpperLeg = { -0.62, 0, -0 }, RightUpperLeg = { 0.62, 0, -0 }, Tail = { -0.1, -0.45, 1.2 } },
		},
		loaf = {
			cz = { LowerTorso = { "k_loaf_LowerTorso", 0, 0.29, 0.939, 3.16, 2.18, 5.022 }, Head = { "k_loaf_Head", 0, 1.039, -0.058, 2.48, 2.078, 1.645 }, Tail = { "k_loaf_Tail", -0.32, -0.023, 0.27, 0.832, 0.285, 0.745 }, TailTip = { "k_loaf_TailTip", -0.153, 0.524, 0, 0.579, 1.275, 0.34 }, OkoL = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 }, OkoP = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 } },
			rest = { Head = { -0, 0.62, -0.95 }, Tail = { 0.2, 0.2, 3 } },
		},
		sock = {
			cz = { LowerTorso = { "k_sock_LowerTorso", 0, 0.15, -0.017, 1.44, 0.74, 1.153 }, UpperTorso = { "k_sock_UpperTorso", 0, 0.31, -0.024, 1.3, 1.22, 1.048 }, Head = { "k_sock_Head", -0.341, 1.571, 0.489, 3.161, 3.143, 3.105 }, LeftUpperArm = { "k_sock_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, LeftLowerArm = { "k_sock_LeftLowerArm", 0, -0.292, -0.01, 0.5, 0.895, 0.52 }, RightUpperArm = { "k_sock_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, RightLowerArm = { "k_sock_LeftLowerArm", 0, -0.292, -0.01, 0.5, 0.895, 0.52 }, LeftUpperLeg = { "k_sock_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, LeftLowerLeg = { "k_sock_LeftLowerLeg", 0, -0.195, -0.16, 0.68, 0.55, 1 }, RightUpperLeg = { "k_sock_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, RightLowerLeg = { "k_sock_RightLowerLeg", 0, -0.195, -0.16, 0.68, 0.55, 1 }, Tail = { "k_sock_Tail", -0.32, -0.023, 0.27, 0.832, 0.285, 0.745 }, TailTip = { "k_sock_TailTip", -0.153, 0.524, -0.008, 0.579, 1.275, 0.314 }, OkoL = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 }, OkoP = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 } },
		},
		bucket = {
			cz = { LowerTorso = { "k_bucket_LowerTorso", 0, 0.15, -0.017, 1.44, 0.74, 1.153 }, UpperTorso = { "k_bucket_UpperTorso", 0, 0.31, -0.024, 1.3, 1.22, 1.048 }, Head = { "k_bucket_Head", 0, 1.09, 0, 2.96, 2.181, 2.96 }, LeftUpperArm = { "k_bucket_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, LeftLowerArm = { "k_bucket_LeftLowerArm", 0, -0.292, -0.01, 0.5, 0.895, 0.52 }, RightUpperArm = { "k_bucket_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, RightLowerArm = { "k_bucket_RightLowerArm", 0.01, -0.39, -1, 0.955, 1.089, 3.8 }, LeftUpperLeg = { "k_bucket_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, LeftLowerLeg = { "k_bucket_LeftLowerLeg", 0, -0.185, -0.16, 0.56, 0.53, 0.9 }, RightUpperLeg = { "k_bucket_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, RightLowerLeg = { "k_bucket_LeftLowerLeg", 0, -0.185, -0.16, 0.56, 0.53, 0.9 }, Tail = { "k_bucket_Tail", -0.32, -0.023, 0.27, 0.832, 0.285, 0.745 }, TailTip = { "k_bucket_TailTip", -0.153, 0.524, -0.008, 0.579, 1.275, 0.314 } },
		},
		yarn = {
			cz = { LowerTorso = { "k_yarn_LowerTorso", 0.372, -0.62, 1.731, 2.227, 0.171, 2.039 }, UpperTorso = { "k_yarn_UpperTorso", 0, 0.516, 0, 3.46, 3.428, 2.592 }, Head = { "k_yarn_Head", 0, 1.039, -0.065, 2.48, 2.078, 1.63 }, LeftUpperArm = { "k_yarn_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, LeftLowerArm = { "k_yarn_LeftLowerArm", 0, -0.292, -0.01, 0.5, 0.895, 0.52 }, RightUpperArm = { "k_yarn_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, RightLowerArm = { "k_yarn_LeftLowerArm", 0, -0.292, -0.01, 0.5, 0.895, 0.52 }, LeftUpperLeg = { "k_yarn_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, LeftLowerLeg = { "k_yarn_LeftLowerLeg", 0, -0.185, -0.16, 0.56, 0.53, 0.9 }, RightUpperLeg = { "k_yarn_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, RightLowerLeg = { "k_yarn_LeftLowerLeg", 0, -0.185, -0.16, 0.56, 0.53, 0.9 }, Tail = { "k_yarn_Tail", -0.32, -0.023, 0.27, 0.832, 0.285, 0.745 }, TailTip = { "k_yarn_TailTip", -0.153, 0.524, -0.008, 0.579, 1.275, 0.314 }, OkoL = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 }, OkoP = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 } },
			rest = { UpperTorso = { -0, 0.55, -0 }, Head = { -0, 1.2, -0 }, LeftUpperArm = { -1.24, 0.71, -0 }, RightUpperArm = { 1.24, 0.71, -0 }, Tail = { -0.1, -0.45, 1.1 } },
		},
		cone = {
			cz = { LowerTorso = { "k_hero_LowerTorso", 0, 0.15, -0.017, 1.44, 0.74, 1.153 }, UpperTorso = { "k_cone_UpperTorso", 0, 0.354, -0.015, 1.58, 1.307, 1.369 }, Head = { "k_cone_Head", 0, 1.141, -0.674, 4.38, 3.537, 3.344 }, LeftUpperArm = { "k_hero_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, LeftLowerArm = { "k_hero_LeftLowerArm", 0, -0.292, -0.01, 0.5, 0.895, 0.52 }, RightUpperArm = { "k_hero_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, RightLowerArm = { "k_hero_LeftLowerArm", 0, -0.292, -0.01, 0.5, 0.895, 0.52 }, LeftUpperLeg = { "k_hero_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, LeftLowerLeg = { "k_hero_LeftLowerLeg", 0, -0.185, -0.16, 0.56, 0.53, 0.9 }, RightUpperLeg = { "k_hero_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, RightLowerLeg = { "k_hero_LeftLowerLeg", 0, -0.185, -0.16, 0.56, 0.53, 0.9 }, Tail = { "k_hero_Tail", -0.32, -0.023, 0.27, 0.832, 0.285, 0.745 }, TailTip = { "k_hero_TailTip", -0.153, 0.524, 0, 0.579, 1.275, 0.34 }, OkoL = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 }, OkoP = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 } },
		},
		plane = {
			cz = { LowerTorso = { "k_plane_LowerTorso", 0, -0.461, -0.642, 4.917, 1.962, 5.068 }, UpperTorso = { "k_plane_UpperTorso", -0.005, 0.339, 0.56, 1.51, 1.279, 2.392 }, Head = { "k_plane_Head", 0, 1.039, -0.079, 2.48, 2.078, 1.757 }, LeftUpperArm = { "k_sock_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, LeftLowerArm = { "k_sock_LeftLowerArm", 0, -0.292, -0.01, 0.5, 0.895, 0.52 }, RightUpperArm = { "k_sock_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, RightLowerArm = { "k_sock_LeftLowerArm", 0, -0.292, -0.01, 0.5, 0.895, 0.52 }, Tail = { "k_sock_Tail", -0.32, -0.023, 0.27, 0.832, 0.285, 0.745 }, TailTip = { "k_sock_TailTip", -0.153, 0.524, -0.008, 0.579, 1.275, 0.314 }, OkoL = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 }, OkoP = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 } },
			rest = { LowerTorso = { -0, 1, -0 } },
		},
		chef = {
			cz = { LowerTorso = { "k_chef_LowerTorso", 0, 0.15, 0, 1.54, 0.74, 1.2 }, UpperTorso = { "k_chef_UpperTorso", 0, 0.345, -0.017, 1.5, 1.29, 1.305 }, Head = { "k_chef_Head", 0, 1.438, 0, 2.48, 2.875, 2.052 }, LeftUpperArm = { "k_bucket_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, LeftLowerArm = { "k_bucket_LeftLowerArm", 0, -0.292, -0.01, 0.5, 0.895, 0.52 }, RightUpperArm = { "k_bucket_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, RightLowerArm = { "k_chef_RightLowerArm", 0, -0.292, -1.545, 1.954, 0.895, 3.59 }, LeftUpperLeg = { "k_bucket_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, LeftLowerLeg = { "k_bucket_LeftLowerLeg", 0, -0.185, -0.16, 0.56, 0.53, 0.9 }, RightUpperLeg = { "k_bucket_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, RightLowerLeg = { "k_bucket_LeftLowerLeg", 0, -0.185, -0.16, 0.56, 0.53, 0.9 }, Tail = { "k_bucket_Tail", -0.32, -0.023, 0.27, 0.832, 0.285, 0.745 }, TailTip = { "k_bucket_TailTip", -0.153, 0.524, -0.008, 0.579, 1.275, 0.314 }, OkoL = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 }, OkoP = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 } },
		},
		umbrella = {
			cz = { LowerTorso = { "k_umbrella_LowerTorso", 0, 0.05, -0.005, 2.194, 0.94, 1.838 }, UpperTorso = { "k_umbrella_UpperTorso", 0.45, 2.205, -0.1, 5, 5.11, 5 }, Head = { "k_loaf_Head", 0, 1.039, -0.058, 2.48, 2.078, 1.645 }, LeftUpperArm = { "k_umbrella_LeftUpperArm", 0, -0.08, 0, 0.514, 0.8, 0.54 }, LeftLowerArm = { "k_umbrella_LeftLowerArm", 0, -0.292, -0.005, 0.655, 0.895, 0.65 }, RightUpperArm = { "k_umbrella_LeftUpperArm", 0, -0.08, 0, 0.514, 0.8, 0.54 }, RightLowerArm = { "k_umbrella_LeftLowerArm", 0, -0.292, -0.005, 0.655, 0.895, 0.65 }, LeftUpperLeg = { "k_umbrella_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, LeftLowerLeg = { "k_umbrella_LeftLowerLeg", 0, -0.19, -0.16, 0.68, 0.54, 1.04 }, RightUpperLeg = { "k_umbrella_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, RightLowerLeg = { "k_umbrella_LeftLowerLeg", 0, -0.19, -0.16, 0.68, 0.54, 1.04 }, Tail = { "k_loaf_Tail", -0.32, -0.023, 0.27, 0.832, 0.285, 0.745 }, TailTip = { "k_loaf_TailTip", -0.153, 0.524, 0, 0.579, 1.275, 0.34 }, OkoL = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 }, OkoP = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 } },
		},
		sushi = {
			cz = { LowerTorso = { "k_sushi_LowerTorso", 0, 0.2, 0.994, 3.12, 2.24, 5.113 }, Head = { "k_sushi_Head", 0, 1.039, -0.065, 2.48, 2.078, 1.63 }, Tail = { "k_yarn_Tail", -0.32, -0.023, 0.27, 0.832, 0.285, 0.745 }, TailTip = { "k_yarn_TailTip", -0.153, 0.524, -0.008, 0.579, 1.275, 0.314 }, OkoL = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 }, OkoP = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 } },
			rest = { Head = { -0, 0.62, -1 }, Tail = { 0.2, 0.2, 3 } },
		},
		cactus = {
			cz = { LowerTorso = { "k_cactus_LowerTorso", 0, -0.05, -0.009, 2.711, 1.34, 2.701 }, UpperTorso = { "k_cactus_UpperTorso", -0.008, 0.322, 0.018, 2.281, 1.624, 1.933 }, Head = { "k_cactus_Head", 0.005, 1.1, 0.194, 2.486, 2.22, 2.147 }, LeftUpperArm = { "k_cactus_LeftUpperArm", -0.22, -0.08, -0.009, 1.1, 0.67, 0.582 }, LeftLowerArm = { "k_cactus_LeftLowerArm", -0.597, 0.645, -0.009, 0.784, 1.29, 0.582 }, RightUpperArm = { "k_cactus_RightUpperArm", 0.22, -0.08, -0.009, 1.1, 0.67, 0.582 }, RightLowerArm = { "k_cactus_RightLowerArm", 0.597, 0.645, -0.009, 0.784, 1.29, 0.582 }, OkoL = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 }, OkoP = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 } },
			rest = { UpperTorso = { -0, 0.55, -0 }, LeftUpperArm = { -0.9, 0.71, -0 }, RightUpperArm = { 0.9, 0.71, -0 } },
		},
		banana = {
			cz = { LowerTorso = { "k_banana_LowerTorso", 0, 0.02, 0.03, 1.6, 1.14, 1.34 }, UpperTorso = { "k_banana_UpperTorso", 0, 0.24, 0.123, 3.822, 1.44, 3.505 }, Head = { "k_banana_Head", 0, 1.645, 0.065, 2.48, 3.289, 1.89 }, LeftUpperArm = { "k_banana_LeftUpperArm", 0, -0.08, -0.008, 0.532, 0.8, 0.524 }, LeftLowerArm = { "k_banana_LeftLowerArm", 0, -0.292, -0.01, 0.5, 0.895, 0.52 }, RightUpperArm = { "k_banana_LeftUpperArm", 0, -0.08, -0.008, 0.532, 0.8, 0.524 }, RightLowerArm = { "k_banana_LeftLowerArm", 0, -0.292, -0.01, 0.5, 0.895, 0.52 }, LeftUpperLeg = { "k_umbrella_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, LeftLowerLeg = { "k_banana_LeftLowerLeg", 0, -0.185, -0.16, 0.56, 0.53, 0.9 }, RightUpperLeg = { "k_umbrella_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, RightLowerLeg = { "k_banana_LeftLowerLeg", 0, -0.185, -0.16, 0.56, 0.53, 0.9 }, OkoL = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 }, OkoP = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 } },
		},
		ninja = {
			cz = { LowerTorso = { "k_ninja_LowerTorso", 0, 0.067, -0.023, 1.5, 0.987, 1.226 }, UpperTorso = { "k_ninja_UpperTorso", 0.117, 0.599, 0.199, 1.921, 2.439, 1.459 }, Head = { "k_ninja_Head", 0, 1.014, 0.794, 2.005, 2.128, 3.349 }, LeftUpperArm = { "k_ninja_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, LeftLowerArm = { "k_ninja_LeftLowerArm", 0, -0.292, -0.01, 0.5, 0.895, 0.52 }, RightUpperArm = { "k_ninja_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, RightLowerArm = { "k_ninja_RightLowerArm", 0, -0.292, -0.966, 0.5, 0.895, 2.532 }, LeftUpperLeg = { "k_ninja_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, LeftLowerLeg = { "k_ninja_LeftLowerLeg", 0, -0.185, -0.16, 0.56, 0.53, 0.9 }, RightUpperLeg = { "k_ninja_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, RightLowerLeg = { "k_ninja_LeftLowerLeg", 0, -0.185, -0.16, 0.56, 0.53, 0.9 }, Tail = { "k_ninja_Tail", -0.32, -0.023, 0.27, 0.832, 0.285, 0.745 }, TailTip = { "k_ninja_TailTip", -0.153, 0.524, -0.008, 0.579, 1.275, 0.314 }, OkoL = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 }, OkoP = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 } },
			okoZ = 0.87,
		},
		disco = {
			cz = { LowerTorso = { "k_disco_LowerTorso", 0, 0.145, -0.002, 1.5, 0.75, 1.183 }, UpperTorso = { "k_disco_UpperTorso", 0, 0.319, -0.101, 1.3, 1.238, 1.202 }, Head = { "k_disco_Head", 0, 1.48, 0.1, 2.714, 2.961, 2.509 }, LeftUpperArm = { "k_sock_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, LeftLowerArm = { "k_disco_LeftLowerArm", 0, -0.292, -0.007, 0.913, 0.895, 0.907 }, RightUpperArm = { "k_sock_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, RightLowerArm = { "k_disco_LeftLowerArm", 0, -0.292, -0.007, 0.913, 0.895, 0.907 }, LeftUpperLeg = { "k_disco_LeftUpperLeg", 0, -0.12, -0.009, 0.611, 0.78, 0.601 }, LeftLowerLeg = { "k_disco_LeftLowerLeg", 0, -0.16, -0.045, 1.092, 0.58, 1.13 }, RightUpperLeg = { "k_disco_LeftUpperLeg", 0, -0.12, -0.009, 0.611, 0.78, 0.601 }, RightLowerLeg = { "k_disco_LeftLowerLeg", 0, -0.16, -0.045, 1.092, 0.58, 1.13 }, Tail = { "k_sock_Tail", -0.32, -0.023, 0.27, 0.832, 0.285, 0.745 }, TailTip = { "k_disco_TailTip", -0.153, 0.524, -0.008, 0.579, 1.275, 0.314 } },
		},
		rocket = {
			cz = { LowerTorso = { "k_rocket_LowerTorso", 0.41, -0.7, -0.529, 2.98, 3.313, 6.342 }, UpperTorso = { "k_rocket_UpperTorso", -0.005, 0.339, 0.56, 1.51, 1.279, 2.392 }, Head = { "k_rocket_Head", 0, 1.039, -0.079, 2.48, 2.078, 1.757 }, LeftUpperArm = { "k_hero_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, LeftLowerArm = { "k_hero_LeftLowerArm", 0, -0.292, -0.01, 0.5, 0.895, 0.52 }, RightUpperArm = { "k_hero_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, RightLowerArm = { "k_hero_LeftLowerArm", 0, -0.292, -0.01, 0.5, 0.895, 0.52 }, Tail = { "k_hero_Tail", -0.32, -0.023, 0.27, 0.832, 0.285, 0.745 }, TailTip = { "k_hero_TailTip", -0.153, 0.524, 0, 0.579, 1.275, 0.34 }, OkoL = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 }, OkoP = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 }, Plomien = { "k_rocket_Plomien", 0, -0.711, 3.275, 1.029, 1.019, 2.25 } },
			kosci = { Plomien = { "LowerTorso", -0, 0, -0 } },
			rest = { LowerTorso = { -0, 1.7, -0 }, UpperTorso = { -0, 0.25, 0.2 } },
		},
		knight = {
			cz = { LowerTorso = { "k_knight_LowerTorso", 0, 0.15, 0, 1.58, 0.74, 1.26 }, UpperTorso = { "k_knight_UpperTorso", 0, 0.315, -0.009, 1.54, 1.23, 1.278 }, Head = { "k_knight_Head", 0.003, 1.405, 0.255, 2.487, 2.809, 2.647 }, LeftUpperArm = { "k_knight_LeftUpperArm", 0.005, -0.037, 0, 0.699, 0.755, 0.684 }, LeftLowerArm = { "k_knight_LeftLowerArm", -0.25, -0.392, -0.3, 1.001, 2.078, 1.417 }, RightUpperArm = { "k_knight_LeftUpperArm", 0.005, -0.037, 0, 0.699, 0.755, 0.684 }, RightLowerArm = { "k_knight_RightLowerArm", 0, -0.292, -1.054, 0.96, 0.895, 3.298 }, LeftUpperLeg = { "k_sock_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, LeftLowerLeg = { "k_knight_LeftLowerLeg", 0, -0.18, -0.16, 0.673, 0.54, 0.98 }, RightUpperLeg = { "k_sock_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, RightLowerLeg = { "k_knight_LeftLowerLeg", 0, -0.18, -0.16, 0.673, 0.54, 0.98 }, Tail = { "k_sock_Tail", -0.32, -0.023, 0.27, 0.832, 0.285, 0.745 }, TailTip = { "k_sock_TailTip", -0.153, 0.524, -0.008, 0.579, 1.275, 0.314 }, OkoL = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 }, OkoP = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 } },
		},
		wizard = {
			cz = { LowerTorso = { "k_wizard_LowerTorso", -0.008, -0.051, 0, 2.344, 1.211, 2.117 }, UpperTorso = { "k_wizard_UpperTorso", 0, 0.3, 0, 1.44, 1.24, 1.14 }, Head = { "k_wizard_Head", 0, 1.475, 0.052, 3.524, 4.101, 3.534 }, LeftUpperArm = { "k_wizard_LeftUpperArm", 0, -0.08, -0.008, 0.532, 0.8, 0.524 }, LeftLowerArm = { "k_wizard_LeftLowerArm", 0, -0.292, -0.007, 0.913, 0.895, 0.907 }, RightUpperArm = { "k_wizard_LeftUpperArm", 0, -0.08, -0.008, 0.532, 0.8, 0.524 }, RightLowerArm = { "k_wizard_RightLowerArm", -0, 0.438, -0.112, 1.06, 3.803, 1.118 }, LeftUpperLeg = { "k_box_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, LeftLowerLeg = { "k_box_LeftLowerLeg", 0, -0.185, -0.16, 0.56, 0.53, 0.9 }, RightUpperLeg = { "k_box_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, RightLowerLeg = { "k_box_LeftLowerLeg", 0, -0.185, -0.16, 0.56, 0.53, 0.9 }, Tail = { "k_box_Tail", -0.32, -0.023, 0.27, 0.832, 0.285, 0.745 }, TailTip = { "k_box_TailTip", -0.153, 0.524, 0, 0.579, 1.275, 0.34 }, OkoL = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 }, OkoP = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 } },
		},
		long = {
			cz = { LowerTorso = { "k_long_LowerTorso", 0, 2.24, -0.017, 1.44, 4.92, 1.153 }, UpperTorso = { "k_long_UpperTorso", 0, 0.326, -0.066, 1.46, 1.253, 1.368 }, Head = { "k_box_Head", 0, 1.039, -0.058, 2.48, 2.078, 1.645 }, LeftUpperArm = { "k_box_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, LeftLowerArm = { "k_box_LeftLowerArm", 0, -0.292, -0.01, 0.5, 0.895, 0.52 }, RightUpperArm = { "k_box_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, RightLowerArm = { "k_box_LeftLowerArm", 0, -0.292, -0.01, 0.5, 0.895, 0.52 }, LeftUpperLeg = { "k_box_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, LeftLowerLeg = { "k_box_LeftLowerLeg", 0, -0.185, -0.16, 0.56, 0.53, 0.9 }, RightUpperLeg = { "k_box_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, RightLowerLeg = { "k_box_LeftLowerLeg", 0, -0.185, -0.16, 0.56, 0.53, 0.9 }, Tail = { "k_box_Tail", -0.32, -0.023, 0.27, 0.832, 0.285, 0.745 }, TailTip = { "k_box_TailTip", -0.153, 0.524, 0, 0.579, 1.275, 0.34 }, OkoL = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 }, OkoP = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 } },
			rest = { UpperTorso = { -0, 4.65, -0 } },
		},
		astro = {
			cz = { LowerTorso = { "k_astro_LowerTorso", 0, 0.155, 0, 1.7, 0.89, 1.34 }, UpperTorso = { "k_astro_UpperTorso", 0, 0.36, 0.327, 1.62, 1.54, 2.329 }, Head = { "k_astro_Head", 0, 1.19, 0.243, 3.5, 3.86, 2.672 }, LeftUpperArm = { "k_astro_LeftUpperArm", 0, -0.08, 0, 0.628, 0.9, 0.66 }, LeftLowerArm = { "k_astro_LeftLowerArm", 0, -0.26, -0.007, 0.693, 1.06, 0.686 }, RightUpperArm = { "k_astro_RightUpperArm", 0.028, -0.08, 0, 0.684, 0.9, 0.66 }, RightLowerArm = { "k_astro_LeftLowerArm", 0, -0.26, -0.007, 0.693, 1.06, 0.686 }, LeftUpperLeg = { "k_astro_LeftUpperLeg", 0, -0.12, 0, 0.68, 0.5, 0.7 }, LeftLowerLeg = { "k_astro_LeftLowerLeg", 0, -0.19, -0.15, 0.72, 0.56, 1.06 }, RightUpperLeg = { "k_astro_LeftUpperLeg", 0, -0.12, 0, 0.68, 0.5, 0.7 }, RightLowerLeg = { "k_astro_LeftLowerLeg", 0, -0.19, -0.15, 0.72, 0.56, 1.06 }, Tail = { "k_hero_Tail", -0.32, -0.023, 0.27, 0.832, 0.285, 0.745 }, TailTip = { "k_hero_TailTip", -0.153, 0.524, 0, 0.579, 1.275, 0.34 }, OkoL = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 }, OkoP = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 } },
		},
		volcano = {
			cz = { LowerTorso = { "k_volcano_LowerTorso", 0, 0.15, -0.035, 1.44, 0.74, 1.19 }, UpperTorso = { "k_volcano_UpperTorso", 0, 0.31, -0.025, 1.3, 1.22, 1.15 }, Head = { "k_volcano_Head", 0, 1.407, 0.076, 2.48, 2.815, 2.273 }, LeftUpperArm = { "k_volcano_LeftUpperArm", 0, -0.08, -0.02, 0.409, 0.67, 0.47 }, LeftLowerArm = { "k_volcano_LeftLowerArm", 0, -0.292, -0.01, 0.5, 0.895, 0.52 }, RightUpperArm = { "k_volcano_LeftUpperArm", 0, -0.08, -0.02, 0.409, 0.67, 0.47 }, RightLowerArm = { "k_volcano_LeftLowerArm", 0, -0.292, -0.01, 0.5, 0.895, 0.52 }, LeftUpperLeg = { "k_volcano_LeftUpperLeg", 0, -0.12, -0.02, 0.54, 0.46, 0.6 }, LeftLowerLeg = { "k_volcano_LeftLowerLeg", 0, -0.185, -0.16, 0.56, 0.53, 0.9 }, RightUpperLeg = { "k_volcano_LeftUpperLeg", 0, -0.12, -0.02, 0.54, 0.46, 0.6 }, RightLowerLeg = { "k_volcano_LeftLowerLeg", 0, -0.185, -0.16, 0.56, 0.53, 0.9 }, Tail = { "k_volcano_Tail", -0.32, -0.023, 0.27, 0.832, 0.285, 0.745 }, TailTip = { "k_volcano_TailTip", -0.153, 0.524, -0.008, 0.579, 1.275, 0.314 }, OkoL = { "k_volcano_OkoL", 0.002, 0, 0, 0.372, 0.5, 0.138 }, OkoP = { "k_volcano_OkoL", 0.002, 0, 0, 0.372, 0.5, 0.138 } },
		},
		ghost = {
			cz = { LowerTorso = { "k_ghost_LowerTorso", 0.006, -0.342, 0.425, 2.173, 1.923, 3.07 }, UpperTorso = { "k_ghost_UpperTorso", 0, 0.313, -0.099, 1.42, 1.226, 1.401 }, Head = { "k_ghost_Head", 0, 1.039, -0.065, 2.48, 2.078, 1.63 }, LeftUpperArm = { "k_ghost_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, LeftLowerArm = { "k_ghost_LeftLowerArm", 0, -0.292, -0.009, 0.831, 0.895, 0.823 }, RightUpperArm = { "k_ghost_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, RightLowerArm = { "k_ghost_LeftLowerArm", 0, -0.292, -0.009, 0.831, 0.895, 0.823 }, OkoL = { "k_ghost_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 }, OkoP = { "k_ghost_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 }, Ogniki = { "k_ghost_Ogniki", -0.05, 0.945, 0, 3, 1.99, 1.285 } },
			kosci = { Ogniki = { "LowerTorso", -0, 0, -0 } },
			rest = { LowerTorso = { -0, 1.15, -0 } },
		},
		dragon = {
			cz = { LowerTorso = { "k_dragon_LowerTorso", 0, 0.15, 0.186, 1.44, 0.74, 1.558 }, UpperTorso = { "k_dragon_UpperTorso", 0, 1.079, 0.588, 5.089, 2.757, 2.329 }, Head = { "k_dragon_Head", 0, 1.325, 0.212, 3.068, 2.65, 2.237 }, LeftUpperArm = { "k_dragon_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, LeftLowerArm = { "k_dragon_LeftLowerArm", 0, -0.343, -0.01, 0.5, 0.995, 0.52 }, RightUpperArm = { "k_dragon_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, RightLowerArm = { "k_dragon_LeftLowerArm", 0, -0.343, -0.01, 0.5, 0.995, 0.52 }, LeftUpperLeg = { "k_dragon_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, LeftLowerLeg = { "k_dragon_LeftLowerLeg", 0, -0.185, -0.245, 0.56, 0.53, 1.07 }, RightUpperLeg = { "k_dragon_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, RightLowerLeg = { "k_dragon_LeftLowerLeg", 0, -0.185, -0.245, 0.56, 0.53, 1.07 }, Tail = { "k_dragon_Tail", -0.32, -0.023, 0.27, 0.832, 0.285, 0.745 }, TailTip = { "k_dragon_TailTip", -0.266, 0.817, -0.008, 0.805, 1.861, 0.314 }, OkoL = { "k_volcano_OkoL", 0.002, 0, 0, 0.372, 0.5, 0.138 }, OkoP = { "k_volcano_OkoL", 0.002, 0, 0, 0.372, 0.5, 0.138 } },
		},
		angel = {
			cz = { LowerTorso = { "k_angel_LowerTorso", -0.006, -0.475, 0.015, 2.896, 2.101, 2.705 }, UpperTorso = { "k_angel_UpperTorso", 0, 0.929, 0.126, 5.016, 2.458, 1.567 }, Head = { "k_angel_Head", 0, 1.297, 0.046, 2.48, 2.595, 1.851 }, LeftUpperArm = { "k_sock_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, LeftLowerArm = { "k_angel_LeftLowerArm", 0, -0.292, -0.009, 0.831, 0.895, 0.823 }, RightUpperArm = { "k_sock_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, RightLowerArm = { "k_angel_RightLowerArm", 0, -0.152, -0.775, 0.975, 1.176, 2.356 }, Tail = { "k_sock_Tail", -0.32, -0.023, 0.27, 0.832, 0.285, 0.745 }, TailTip = { "k_sock_TailTip", -0.153, 0.524, -0.008, 0.579, 1.275, 0.314 }, OkoL = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 }, OkoP = { "k_hero_OkoL", 0.002, 0, -0.01, 0.372, 0.5, 0.158 } },
			rest = { LowerTorso = { -0, 1.35, -0 } },
		},
		galaxy = {
			cz = { LowerTorso = { "k_galaxy_LowerTorso", 0.006, 0.205, 0.018, 1.548, 0.849, 1.288 }, UpperTorso = { "k_galaxy_UpperTorso", 0.01, 0.385, 0.011, 1.504, 1.25, 1.197 }, Head = { "k_galaxy_Head", 0, 1.039, -0.009, 2.005, 2.078, 1.742 }, LeftUpperArm = { "k_galaxy_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, LeftLowerArm = { "k_galaxy_LeftLowerArm", 0.025, -0.292, 0.015, 0.596, 0.895, 0.601 }, RightUpperArm = { "k_galaxy_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, RightLowerArm = { "k_galaxy_RightLowerArm", -0.016, -0.292, -0.002, 0.567, 0.895, 0.604 }, LeftUpperLeg = { "k_galaxy_LeftUpperLeg", 0.001, -0.12, 0.015, 0.649, 0.46, 0.727 }, LeftLowerLeg = { "k_galaxy_LeftLowerLeg", 0, -0.185, -0.16, 0.56, 0.53, 0.9 }, RightUpperLeg = { "k_galaxy_RightUpperLeg", 0.028, -0.084, -0.006, 0.712, 0.532, 0.746 }, RightLowerLeg = { "k_galaxy_LeftLowerLeg", 0, -0.185, -0.16, 0.56, 0.53, 0.9 }, Tail = { "k_galaxy_Tail", -0.32, -0.023, 0.27, 0.832, 0.285, 0.745 }, TailTip = { "k_galaxy_TailTip", -0.153, 0.524, -0.008, 0.579, 1.275, 0.314 }, OkoL = { "k_galaxy_OkoL", 0.002, 0, 0, 0.372, 0.5, 0.138 }, OkoP = { "k_galaxy_OkoL", 0.002, 0, 0, 0.372, 0.5, 0.138 }, Orbita = { "k_galaxy_Orbita", -0.182, 0, 0.199, 5.835, 0.96, 5.869 } },
			kosci = { Orbita = { "LowerTorso", -0, 1.5, -0 } },
		},
		blackhole = {
			cz = { LowerTorso = { "k_blackhole_LowerTorso", 0, 0.15, 0, 1.44, 0.74, 1.12 }, UpperTorso = { "k_blackhole_UpperTorso", 0, 0.34, 0, 1.3, 1.16, 1 }, Head = { "k_blackhole_Head", 0, 1.065, -0.065, 2.115, 2.129, 1.63 }, LeftUpperArm = { "k_blackhole_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, LeftLowerArm = { "k_blackhole_LeftLowerArm", 0, -0.292, -0.01, 0.5, 0.895, 0.52 }, RightUpperArm = { "k_blackhole_LeftUpperArm", 0, -0.08, 0, 0.409, 0.67, 0.43 }, RightLowerArm = { "k_blackhole_LeftLowerArm", 0, -0.292, -0.01, 0.5, 0.895, 0.52 }, LeftUpperLeg = { "k_blackhole_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, LeftLowerLeg = { "k_blackhole_LeftLowerLeg", 0, -0.185, -0.16, 0.56, 0.53, 0.9 }, RightUpperLeg = { "k_blackhole_LeftUpperLeg", 0, -0.12, 0, 0.54, 0.46, 0.56 }, RightLowerLeg = { "k_blackhole_LeftLowerLeg", 0, -0.185, -0.16, 0.56, 0.53, 0.9 }, Tail = { "k_blackhole_Tail", -0.32, -0.023, 0.27, 0.832, 0.285, 0.745 }, TailTip = { "k_blackhole_TailTip", -0.153, 0.524, -0.008, 0.579, 1.275, 0.314 }, OkoL = { "k_galaxy_OkoL", 0.002, 0, 0, 0.372, 0.5, 0.138 }, OkoP = { "k_galaxy_OkoL", 0.002, 0, 0, 0.372, 0.5, 0.138 }, Dysk = { "k_blackhole_Dysk", 0, 0.045, 0, 8.16, 0.13, 8.16 }, Aura = { "k_blackhole_Aura", 0, 0, 0, 4.502, 5.04, 0.04 } },
			kosci = { Dysk = { "LowerTorso", -0, 0.9, -0 }, Aura = { "LowerTorso", -0, 1.35, 0.9 } },
		},
	},
	armia = {
		hero = {
			cz = { cialo = { "a_hero_cialo", 0, 0.51, -0.089, 1.46, 1.46, 1.344 }, glowa = { "a_hero_glowa", 0, 1.016, -0.065, 2.005, 2.033, 1.63 }, rekaL = { "a_hero_rekaL", 0, -0.383, -0.01, 0.5, 1.275, 0.52 }, rekaP = { "a_hero_rekaL", 0, -0.383, -0.01, 0.5, 1.275, 0.52 }, nogaL = { "a_hero_nogaL", 0, -0.32, -0.15, 0.56, 0.86, 0.88 }, nogaP = { "a_hero_nogaL", 0, -0.32, -0.15, 0.56, 0.86, 0.88 }, ogon = { "a_hero_ogon", -0.494, 0.459, 0.311, 1.165, 1.278, 0.808 } },
		},
		box = {
			cz = { cialo = { "a_box_cialo", 0, 0.847, 0, 4.098, 2.424, 4.324 }, glowa = { "a_box_glowa", 0, 1.016, -0.065, 2.005, 2.033, 1.63 }, rekaL = { "a_box_rekaL", 0, -0.383, -0.01, 0.5, 1.275, 0.52 }, rekaP = { "a_box_rekaL", 0, -0.383, -0.01, 0.5, 1.275, 0.52 }, nogaL = { "a_box_nogaL", 0, -0.32, -0.15, 0.56, 0.86, 0.88 }, nogaP = { "a_box_nogaL", 0, -0.32, -0.15, 0.56, 0.86, 0.88 }, ogon = { "a_box_ogon", -0.494, 0.459, 0.311, 1.165, 1.278, 0.808 } },
			rest = { UpperTorso = { -0, 0.59, -0 }, Head = { -0, 1.12, -0 }, LeftUpperArm = { -1.36, 0.71, -0 }, RightUpperArm = { 1.36, 0.71, -0 }, LeftUpperLeg = { -0.62, 0, -0 }, RightUpperLeg = { 0.62, 0, -0 }, Tail = { -0.1, -0.45, 1.2 } },
		},
		loaf = {
			cz = { cialo = { "a_loaf_cialo", 0, 0.29, 0.947, 3.16, 2.18, 5.005 }, glowa = { "a_loaf_glowa", 0, 1.016, -0.065, 2.005, 2.033, 1.63 }, ogon = { "a_loaf_ogon", -0.494, 0.459, 0.311, 1.165, 1.278, 0.808 } },
			rest = { Head = { -0, 0.62, -0.95 }, Tail = { 0.2, 0.2, 3 } },
		},
		sock = {
			cz = { cialo = { "a_sock_cialo", 0, 0.475, 0, 1.44, 1.39, 1.12 }, glowa = { "a_sock_glowa", -0.39, 1.571, 0.504, 3.1, 3.143, 3.038 }, rekaL = { "a_sock_rekaL", 0, -0.383, -0.01, 0.5, 1.275, 0.52 }, rekaP = { "a_sock_rekaL", 0, -0.383, -0.01, 0.5, 1.275, 0.52 }, nogaL = { "a_sock_nogaL", 0, -0.33, -0.16, 0.68, 0.88, 1 }, nogaP = { "a_sock_nogaP", 0, -0.33, -0.16, 0.68, 0.88, 1 }, ogon = { "a_sock_ogon", -0.494, 0.459, 0.311, 1.165, 1.278, 0.808 } },
		},
		bucket = {
			cz = { cialo = { "a_bucket_cialo", 0, 0.475, 0, 1.44, 1.39, 1.12 }, glowa = { "a_bucket_glowa", 0, 1.095, 0, 2.96, 2.19, 2.96 }, rekaL = { "a_bucket_rekaL", 0, -0.383, -0.01, 0.5, 1.275, 0.52 }, rekaP = { "a_bucket_rekaP", 0.014, -0.431, -1, 0.922, 1.372, 3.8 }, nogaL = { "a_bucket_nogaL", 0, -0.32, -0.15, 0.56, 0.86, 0.88 }, nogaP = { "a_bucket_nogaL", 0, -0.32, -0.15, 0.56, 0.86, 0.88 }, ogon = { "a_bucket_ogon", -0.494, 0.459, 0.311, 1.165, 1.278, 0.808 } },
		},
		yarn = {
			cz = { cialo = { "a_yarn_cialo", 0.005, 1.09, 0, 3.434, 3.38, 2.584 }, glowa = { "a_yarn_glowa", 0, 1.016, -0.065, 2.005, 2.033, 1.63 }, rekaL = { "a_yarn_rekaL", 0, -0.383, -0.01, 0.5, 1.275, 0.52 }, rekaP = { "a_yarn_rekaL", 0, -0.383, -0.01, 0.5, 1.275, 0.52 }, nogaL = { "a_yarn_nogaL", 0, -0.32, -0.15, 0.56, 0.86, 0.88 }, nogaP = { "a_yarn_nogaL", 0, -0.32, -0.15, 0.56, 0.86, 0.88 }, ogon = { "a_yarn_ogon", -0.494, 0.459, 0.311, 1.165, 1.278, 0.808 } },
			rest = { UpperTorso = { -0, 0.55, -0 }, Head = { -0, 1.2, -0 }, LeftUpperArm = { -1.24, 0.71, -0 }, RightUpperArm = { 1.24, 0.71, -0 }, Tail = { -0.1, -0.45, 1.1 } },
		},
		cone = {
			cz = { cialo = { "a_cone_cialo", -0.024, 0.53, -0.012, 1.532, 1.5, 1.363 }, glowa = { "a_cone_glowa", 0, 1.134, -0.664, 4.38, 3.523, 3.323 }, rekaL = { "a_hero_rekaL", 0, -0.383, -0.01, 0.5, 1.275, 0.52 }, rekaP = { "a_hero_rekaL", 0, -0.383, -0.01, 0.5, 1.275, 0.52 }, nogaL = { "a_hero_nogaL", 0, -0.32, -0.15, 0.56, 0.86, 0.88 }, nogaP = { "a_hero_nogaL", 0, -0.32, -0.15, 0.56, 0.86, 0.88 }, ogon = { "a_hero_ogon", -0.494, 0.459, 0.311, 1.165, 1.278, 0.808 } },
		},
		plane = {
			cz = { cialo = { "a_plane_cialo", 0, -0.094, -0.632, 4.906, 2.689, 5.045 }, glowa = { "a_plane_glowa", 0, 1.016, -0.079, 2.005, 2.033, 1.759 }, rekaL = { "a_sock_rekaL", 0, -0.383, -0.01, 0.5, 1.275, 0.52 }, rekaP = { "a_sock_rekaL", 0, -0.383, -0.01, 0.5, 1.275, 0.52 }, ogon = { "a_sock_ogon", -0.494, 0.459, 0.311, 1.165, 1.278, 0.808 } },
			rest = { LowerTorso = { -0, 1, -0 } },
		},
		chef = {
			cz = { cialo = { "a_chef_cialo", 0, 0.52, -0.017, 1.54, 1.48, 1.305 }, glowa = { "a_chef_glowa", 0.014, 1.438, 0, 2.162, 2.875, 2.011 }, rekaL = { "a_bucket_rekaL", 0, -0.383, -0.01, 0.5, 1.275, 0.52 }, rekaP = { "a_chef_rekaP", 0, -0.383, -1.545, 1.864, 1.275, 3.59 }, nogaL = { "a_bucket_nogaL", 0, -0.32, -0.15, 0.56, 0.86, 0.88 }, nogaP = { "a_bucket_nogaL", 0, -0.32, -0.15, 0.56, 0.86, 0.88 }, ogon = { "a_bucket_ogon", -0.494, 0.459, 0.311, 1.165, 1.278, 0.808 } },
		},
		umbrella = {
			cz = { cialo = { "a_umbrella_cialo", 0.45, 2.295, -0.1, 5, 5.43, 5 }, glowa = { "a_loaf_glowa", 0, 1.016, -0.065, 2.005, 2.033, 1.63 }, rekaL = { "a_umbrella_rekaL", 0, -0.35, -0.016, 0.643, 1.34, 0.627 }, rekaP = { "a_umbrella_rekaL", 0, -0.35, -0.016, 0.643, 1.34, 0.627 }, nogaL = { "a_umbrella_nogaL", 0, -0.325, -0.16, 0.68, 0.87, 1.04 }, nogaP = { "a_umbrella_nogaL", 0, -0.325, -0.16, 0.68, 0.87, 1.04 }, ogon = { "a_loaf_ogon", -0.494, 0.459, 0.311, 1.165, 1.278, 0.808 } },
		},
		sushi = {
			cz = { cialo = { "a_sushi_cialo", 0, 0.2, 1.001, 3.12, 2.24, 5.098 }, glowa = { "a_sushi_glowa", 0, 1.016, -0.065, 2.005, 2.033, 1.63 }, ogon = { "a_yarn_ogon", -0.494, 0.459, 0.311, 1.165, 1.278, 0.808 } },
			rest = { Head = { -0, 0.62, -1 }, Tail = { 0.2, 0.2, 3 } },
		},
		cactus = {
			cz = { cialo = { "a_cactus_cialo", 0, 0.473, 0, 2.587, 2.387, 2.72 }, glowa = { "a_cactus_glowa", 0.046, 1.1, 0.167, 2.233, 2.22, 2.094 }, rekaL = { "a_cactus_rekaL", -0.329, 0.297, 0, 1.319, 1.425, 0.6 }, rekaP = { "a_cactus_rekaP", 0.329, 0.297, 0, 1.319, 1.425, 0.6 } },
			rest = { UpperTorso = { -0, 0.55, -0 }, LeftUpperArm = { -0.9, 0.71, -0 }, RightUpperArm = { 0.9, 0.71, -0 } },
		},
		banana = {
			cz = { cialo = { "a_banana_cialo", 0, 0.33, 0.101, 3.738, 1.76, 3.424 }, glowa = { "a_banana_glowa", 0, 1.643, 0.065, 2.005, 3.287, 1.89 }, rekaL = { "a_banana_rekaL", 0, -0.35, 0, 0.5, 1.34, 0.54 }, rekaP = { "a_banana_rekaL", 0, -0.35, 0, 0.5, 1.34, 0.54 }, nogaL = { "a_banana_nogaL", 0, -0.32, -0.15, 0.56, 0.86, 0.88 }, nogaP = { "a_banana_nogaL", 0, -0.32, -0.15, 0.56, 0.86, 0.88 } },
		},
		ninja = {
			cz = { cialo = { "a_ninja_cialo", 0.117, 0.823, 0.138, 1.921, 2.492, 1.548 }, glowa = { "a_ninja_glowa", 0, 0.992, 0.742, 2.005, 2.083, 3.405 }, rekaL = { "a_ninja_rekaL", 0, -0.383, -0.01, 0.5, 1.275, 0.52 }, rekaP = { "a_ninja_rekaP", 0, -0.383, -0.955, 0.5, 1.275, 2.51 }, nogaL = { "a_ninja_nogaL", 0, -0.32, -0.15, 0.56, 0.86, 0.88 }, nogaP = { "a_ninja_nogaL", 0, -0.32, -0.15, 0.56, 0.86, 0.88 }, ogon = { "a_ninja_ogon", -0.494, 0.459, 0.311, 1.165, 1.278, 0.808 } },
			okoZ = 0.87,
		},
		disco = {
			cz = { cialo = { "a_disco_cialo", 0, 0.472, -0.043, 1.5, 1.404, 1.266 }, glowa = { "a_disco_glowa", 0, 1.469, 0.1, 2.658, 2.938, 2.457 }, rekaL = { "a_disco_rekaL", 0, -0.383, -0.023, 0.897, 1.275, 0.874 }, rekaP = { "a_disco_rekaL", 0, -0.383, -0.023, 0.897, 1.275, 0.874 }, nogaL = { "a_disco_nogaL", 0, -0.24, -0.068, 1.092, 1.02, 1.065 }, nogaP = { "a_disco_nogaL", 0, -0.24, -0.068, 1.092, 1.02, 1.065 }, ogon = { "a_disco_ogon", -0.494, 0.459, 0.311, 1.165, 1.278, 0.808 } },
		},
		rocket = {
			cz = { cialo = { "a_rocket_cialo", 0.41, -0.55, -0.54, 2.98, 3.6, 6.319 }, glowa = { "a_rocket_glowa", 0, 1.016, -0.079, 2.005, 2.033, 1.759 }, rekaL = { "a_hero_rekaL", 0, -0.383, -0.01, 0.5, 1.275, 0.52 }, rekaP = { "a_hero_rekaL", 0, -0.383, -0.01, 0.5, 1.275, 0.52 }, ogon = { "a_hero_ogon", -0.494, 0.459, 0.311, 1.165, 1.278, 0.808 }, Plomien = { "a_rocket_Plomien", 0, -0.716, 3.275, 1.024, 1.009, 2.25 } },
			kosci = { Plomien = { "LowerTorso", -0, 0, -0 } },
			rest = { LowerTorso = { -0, 1.7, -0 }, UpperTorso = { -0, 0.25, 0.2 } },
		},
		knight = {
			cz = { cialo = { "a_knight_cialo", 0, 0.48, -0.008, 1.58, 1.4, 1.277 }, glowa = { "a_knight_glowa", 0.004, 1.405, 0.253, 2.477, 2.809, 2.626 }, rekaL = { "a_knight_rekaL", -0.202, -0.645, -0.3, 1.089, 1.983, 1.403 }, rekaP = { "a_knight_rekaP", 0, -0.34, -1.03, 0.96, 1.36, 3.242 }, nogaL = { "a_knight_nogaL", 0, -0.32, -0.16, 0.663, 0.86, 0.98 }, nogaP = { "a_knight_nogaL", 0, -0.32, -0.16, 0.663, 0.86, 0.98 }, ogon = { "a_sock_ogon", -0.494, 0.459, 0.311, 1.165, 1.278, 0.808 } },
		},
		wizard = {
			cz = { cialo = { "a_wizard_cialo", 0, 0.255, 0, 2.36, 1.83, 2.052 }, glowa = { "a_wizard_glowa", 0, 1.464, 0.017, 3.524, 4.076, 3.462 }, rekaL = { "a_wizard_rekaL", 0, -0.35, -0.023, 0.897, 1.34, 0.874 }, rekaP = { "a_wizard_rekaP", 0.001, 0.158, -0.121, 1.046, 3.803, 1.072 }, nogaL = { "a_box_nogaL", 0, -0.32, -0.15, 0.56, 0.86, 0.88 }, nogaP = { "a_box_nogaL", 0, -0.32, -0.15, 0.56, 0.86, 0.88 }, ogon = { "a_box_ogon", -0.494, 0.459, 0.311, 1.165, 1.278, 0.808 } },
		},
		long = {
			cz = { cialo = { "a_long_cialo", -0.005, 2.7, -0.061, 1.45, 5.84, 1.359 }, glowa = { "a_box_glowa", 0, 1.016, -0.065, 2.005, 2.033, 1.63 }, rekaL = { "a_box_rekaL", 0, -0.383, -0.01, 0.5, 1.275, 0.52 }, rekaP = { "a_box_rekaL", 0, -0.383, -0.01, 0.5, 1.275, 0.52 }, nogaL = { "a_box_nogaL", 0, -0.32, -0.15, 0.56, 0.86, 0.88 }, nogaP = { "a_box_nogaL", 0, -0.32, -0.15, 0.56, 0.86, 0.88 }, ogon = { "a_box_ogon", -0.494, 0.459, 0.311, 1.165, 1.278, 0.808 } },
			rest = { UpperTorso = { -0, 4.65, -0 } },
		},
		astro = {
			cz = { cialo = { "a_astro_cialo", 0, 0.545, 0.324, 1.7, 1.67, 2.321 }, glowa = { "a_astro_glowa", 0, 1.19, 0.234, 3.5, 3.86, 2.689 }, rekaL = { "a_astro_rekaL", 0, -0.35, -0.01, 0.682, 1.44, 0.68 }, rekaP = { "a_astro_rekaP", 0.014, -0.35, -0.01, 0.711, 1.44, 0.68 }, nogaL = { "a_astro_nogaL", 0, -0.32, -0.15, 0.72, 0.9, 1.06 }, nogaP = { "a_astro_nogaL", 0, -0.32, -0.15, 0.72, 0.9, 1.06 }, ogon = { "a_hero_ogon", -0.494, 0.459, 0.311, 1.165, 1.278, 0.808 } },
		},
		volcano = {
			cz = { cialo = { "a_volcano_cialo", 0, 0.475, -0.03, 1.44, 1.39, 1.18 }, glowa = { "a_volcano_glowa", 0, 1.407, 0.065, 2.285, 2.815, 2.25 }, rekaL = { "a_volcano_rekaL", 0, -0.383, -0.01, 0.5, 1.275, 0.52 }, rekaP = { "a_volcano_rekaL", 0, -0.383, -0.01, 0.5, 1.275, 0.52 }, nogaL = { "a_volcano_nogaL", 0, -0.32, -0.15, 0.56, 0.86, 0.88 }, nogaP = { "a_volcano_nogaL", 0, -0.32, -0.15, 0.56, 0.86, 0.88 }, ogon = { "a_volcano_ogon", -0.494, 0.459, 0.311, 1.165, 1.278, 0.808 } },
		},
		ghost = {
			cz = { cialo = { "a_ghost_cialo", 0.008, -0.061, 0.423, 2.155, 2.483, 3.051 }, glowa = { "a_ghost_glowa", 0, 1.016, -0.065, 2.005, 2.033, 1.63 }, rekaL = { "a_ghost_rekaL", 0, -0.383, -0.021, 0.819, 1.275, 0.798 }, rekaP = { "a_ghost_rekaL", 0, -0.383, -0.021, 0.819, 1.275, 0.798 }, Ogniki = { "a_ghost_Ogniki", -0.046, 0.945, 0, 2.977, 1.99, 1.281 } },
			kosci = { Ogniki = { "LowerTorso", -0, 0, -0 } },
			rest = { LowerTorso = { -0, 1.15, -0 } },
		},
		dragon = {
			cz = { cialo = { "a_dragon_cialo", 0, 1.244, 0.584, 5.068, 2.927, 2.321 }, glowa = { "a_dragon_glowa", 0, 1.323, 0.204, 2.996, 2.647, 2.221 }, rekaL = { "a_dragon_rekaL", 0, -0.432, -0.01, 0.5, 1.375, 0.52 }, rekaP = { "a_dragon_rekaL", 0, -0.432, -0.01, 0.5, 1.375, 0.52 }, nogaL = { "a_dragon_nogaL", 0, -0.32, -0.245, 0.56, 0.86, 1.07 }, nogaP = { "a_dragon_nogaL", 0, -0.32, -0.245, 0.56, 0.86, 1.07 }, ogon = { "a_dragon_ogon", -0.614, 0.738, 0.311, 1.405, 1.835, 0.808 } },
		},
		angel = {
			cz = { cialo = { "a_angel_cialo", 0, 0.441, 0.014, 5.014, 3.934, 2.658 }, glowa = { "a_angel_glowa", 0, 1.299, 0.046, 2.005, 2.598, 1.851 }, rekaL = { "a_angel_rekaL", 0, -0.383, -0.021, 0.819, 1.275, 0.798 }, rekaP = { "a_angel_rekaP", 0, -0.383, -0.787, 0.975, 1.275, 2.331 }, ogon = { "a_sock_ogon", -0.494, 0.459, 0.311, 1.165, 1.278, 0.808 } },
			rest = { LowerTorso = { -0, 1.35, -0 } },
		},
		galaxy = {
			cz = { cialo = { "a_galaxy_cialo", 0.018, 0.516, 0.028, 1.613, 1.473, 1.278 }, glowa = { "a_galaxy_glowa", 0, 1.016, -0.03, 2.005, 2.033, 1.699 }, rekaL = { "a_galaxy_rekaL", 0.013, -0.383, -0.011, 0.525, 1.275, 0.618 }, rekaP = { "a_galaxy_rekaP", 0.004, -0.383, 0.001, 0.55, 1.275, 0.641 }, nogaL = { "a_galaxy_nogaL", -0.007, -0.32, -0.113, 0.575, 0.86, 0.954 }, nogaP = { "a_galaxy_nogaP", 0, -0.32, -0.107, 0.56, 0.86, 0.967 }, ogon = { "a_galaxy_ogon", -0.494, 0.459, 0.311, 1.165, 1.278, 0.808 }, Orbita = { "a_galaxy_Orbita", -0.161, 0, 0.181, 5.793, 0.96, 5.833 } },
			kosci = { Orbita = { "LowerTorso", -0, 1.5, -0 } },
		},
		blackhole = {
			cz = { cialo = { "a_blackhole_cialo", 0, 0.475, 0, 1.44, 1.39, 1.12 }, glowa = { "a_blackhole_glowa", 0, 1.042, -0.065, 2.115, 2.085, 1.63 }, rekaL = { "a_blackhole_rekaL", 0, -0.383, -0.01, 0.5, 1.275, 0.52 }, rekaP = { "a_blackhole_rekaL", 0, -0.383, -0.01, 0.5, 1.275, 0.52 }, nogaL = { "a_blackhole_nogaL", 0, -0.32, -0.15, 0.56, 0.86, 0.88 }, nogaP = { "a_blackhole_nogaL", 0, -0.32, -0.15, 0.56, 0.86, 0.88 }, ogon = { "a_blackhole_ogon", -0.494, 0.459, 0.311, 1.165, 1.278, 0.808 }, Dysk = { "a_blackhole_Dysk", 0, 0.045, 0, 8.16, 0.13, 8.16 }, Aura = { "a_blackhole_Aura", 0, 0, 0, 4.502, 5.04, 0.04 } },
			kosci = { Dysk = { "LowerTorso", -0, 0.9, -0 }, Aura = { "LowerTorso", -0, 1.35, 0.9 } },
		},
	},
	rzeczy = {
		butelka = {
			cz = { Podstawa = { "r_butelka_Podstawa", 0, 0.375, 0, 5.7, 3.35, 4.1 }, Butla = { "r_butelka_Butla", 0, 0, -0.235, 3.4, 5.4, 3.17 }, Glowka = { "r_butelka_Glowka", 0, -0.592, -0.875, 2.376, 3.318, 5.15 } },
			kosci = { Podstawa = { "", -0, 1.3, -0 }, Butla = { "", -0, 5, -0 }, Glowka = { "", -0, 9, -0 } },
		},
		laser = {
			cz = { Podstawa = { "r_laser_Podstawa", -0.033, 2.725, -0.035, 6.988, 5.15, 5.538 }, Glowka = { "r_laser_Glowka", 0, 0.09, -0.596, 3.147, 3.02, 6.991 } },
			kosci = { Glowka = { "", -0, 6.7, -0 } },
		},
		toster = {
			cz = { Korpus = { "r_toster_Korpus", 0, 3.305, -0.152, 8.3, 6.61, 5.405 }, Dzwignia = { "r_toster_Dzwignia", 0, 0, 0, 0.8, 0.5, 1.5 }, Tosty = { "r_toster_Tosty", 0, 0, 0, 3.4, 3, 2.4 } },
			kosci = { Tosty = { "", -0, 5.6, -0 }, Dzwignia = { "", -4.3, 4, -0 } },
		},
		blizniak = {
			cz = { Korpus = { "r_blizniak_Korpus", 0, 5.955, -0.216, 11.786, 11.91, 7.675 }, Dzwignia = { "r_blizniak_Dzwignia", 0, 0, 0, 1.136, 0.71, 2.13 }, Tosty = { "r_blizniak_Tosty", 0, 0, 0, 4.828, 4.26, 3.408 } },
			kosci = { Tosty = { "", -0, 8, -0 }, Dzwignia = { "", -6.1, 5.7, -0 } },
		},
		ogorek = {
			cz = { Podstawa = { "r_ogorek_Podstawa", 0.307, 2.095, -0.432, 10.897, 4.409, 7.264 }, Lufa = { "r_ogorek_Lufa", 0, 0.313, -0.233, 3.553, 4.066, 6.934 } },
			kosci = { Lufa = { "", -0, 4, -0 } },
		},
		wiatrak = {
			cz = { Podstawa = { "r_wiatrak_Podstawa", 0, 2.5, 0, 6.894, 5, 7 }, Glowka = { "r_wiatrak_Glowka", 0, 0, 0.304, 8.28, 8.196, 5.392 }, Smigla = { "r_wiatrak_Smigla", 0.22, 0.389, -0.055, 5.969, 5.889, 1.615 } },
			kosci = { Glowka = { "", -0, 7.4, -0 }, Smigla = { "Glowka", -0, 0, -0.95 } },
		},
		czajnik = {
			cz = { Korpus = { "r_czajnik_Korpus", -1.067, 4.573, -0.057, 10.333, 9.146, 8.313 }, Pokrywka = { "r_czajnik_Pokrywka", 0, 0.875, 0, 4.4, 1.75, 4.4 } },
			kosci = { Pokrywka = { "", -0, 6.1, -0 } },
		},
		baza = {
			cz = { Podstawa = { "r_baza_Podstawa", 0, 0.79, 0, 13.2, 1.58, 13.2 }, Klatka = { "r_baza_Klatka", 0, 7.158, 0, 11.28, 14.563, 11.165 }, Klodka = { "r_baza_Klodka", 0, 0.53, -0.071, 2.6, 3.46, 1.143 } },
			kosci = { Klatka = { "", -0, 1.3, -0 }, Klodka = { "", -0, 4.4, -5.8 } },
		},
		krol = {
			cz = { Korpus = { "r_krol_Korpus", 0, 6.738, -0.225, 24.4, 13.876, 22.85 }, Szklo_szklo = { "r_krol_Szklo_szklo", 0, 0, -0.02, 11.98, 13.4, 11.959 }, Pokrywa = { "r_krol_Pokrywa", -0.006, 2.858, -0.006, 13.788, 8.583, 13.788 }, OkoL = { "r_krol_OkoL", 0, 0, -0.155, 4.6, 4.6, 2.28 }, PowiekaL = { "r_krol_PowiekaL", 0, 1.032, 0, 6.08, 3.335, 3.712 }, OkoP = { "r_krol_OkoL", 0, 0, -0.155, 4.6, 4.6, 2.28 }, PowiekaP = { "r_krol_PowiekaL", 0, 1.032, 0, 6.08, 3.335, 3.712 }, Glowa = { "r_krol_Glowa", 0, 1.002, -3.225, 14.6, 6.204, 11.05 }, Szczeka = { "r_krol_Szczeka", 0, -0.121, -3, 13, 2.959, 6 }, Ogniwo = { "r_krol_Ogniwo", -0.026, 0, 0, 3.508, 3.534, 1.5 } },
			kosci = { Szklo = { "Korpus", -0, 19.8, 1.6 }, Pokrywa = { "Korpus", -0, 27.4, 1.6 }, OkoL = { "Korpus", -4.3, 10.4, -9.5 }, OkoP = { "Korpus", 4.3, 10.4, -9.5 }, PowiekaL = { "Korpus", -4.3, 11.5, -9.4 }, PowiekaP = { "Korpus", 4.3, 11.5, -9.4 }, Glowa = { "", -0, 25, -19 }, Szczeka = { "Glowa", -0, -0.6, -2.4 }, Ogniwo = { "", -14, 1.6, -6 } },
		},
		kurz = {
			cz = { Cialo = { "r_kurz_Cialo", 0.029, 1.882, -0.032, 3.112, 3.887, 3.137 } },
			kosci = {},
		},
		gabka = {
			cz = { Cialo = { "r_gabka_Cialo", -0.03, 2.265, 0.109, 6.526, 5.17, 4.617 } },
			kosci = {},
		},
		robot = {
			cz = { Cialo = { "r_robot_Cialo", -0.019, 1.563, 0, 6.961, 3.308, 6.98 } },
			kosci = {},
		},
		karton = {
			cz = { Pudlo = { "r_karton_Pudlo", 0, 2.3, 0.019, 6.338, 4.6, 6.299 }, KlapaP = { "r_karton_KlapaP", 0, 0, 1.5, 5.9, 0.14, 2.96 }, KlapaT = { "r_karton_KlapaP", 0, 0, 1.5, 5.9, 0.14, 2.96 }, KlapaL = { "r_karton_KlapaL", 0, -0.1, 1.1, 5.9, 0.14, 2.2 }, KlapaR = { "r_karton_KlapaL", 0, -0.1, 1.1, 5.9, 0.14, 2.2 }, Tasma = { "r_karton_Tasma", 0, -0.52, -0.07, 1.05, 1.1, 6.24 }, Oczy = { "r_karton_Oczy", 0, 0, -0.029, 2.39, 1.25, 0.258 } },
			kosci = { KlapaP = { "", -0, 4.6, -3 }, KlapaT = { "", -0, 4.6, 3 }, KlapaL = { "", -3, 4.6, -0 }, KlapaR = { "", 3, 4.6, -0 }, Tasma = { "", -0, 4.73, -0 }, Oczy = { "", -0, 2.15, -1.3 } },
		},
		puszka = {
			cz = { Pudlo = { "r_puszka_Pudlo", 0, 1.975, -0.094, 8.52, 3.65, 6.308 }, Wieczko = { "r_puszka_Wieczko", 0, 0.297, -2.9, 8.2, 0.893, 5.8 } },
			kosci = { Wieczko = { "", -0, 3.95, 2.9 } },
		},
		zabawki = {
			cz = { Pudlo = { "r_zabawki_Pudlo", 0, 2.4, 0, 7.3, 5.1, 7.3 }, Wieczko = { "r_zabawki_Wieczko", 0, 0.7, -3.2, 7.1, 1.5, 7.1 }, Korba = { "r_zabawki_Korba", -0.941, 0.832, 0, 1.883, 2.136, 0.782 } },
			kosci = { Wieczko = { "", -0, 4.9, 3.2 }, Korba = { "", -3.4, 2.6, 1.4 } },
		},
		sejf = {
			cz = { Pudlo = { "r_sejf_Pudlo", 0.009, 4.4, 0, 7.765, 9, 6.573 }, Drzwi = { "r_sejf_Drzwi", 2.658, 0, -0.222, 6.185, 5.3, 0.943 }, Kolo = { "r_sejf_Kolo", 0, 0, 0, 2.7, 2.9, 0.7 } },
			kosci = { Drzwi = { "", -2.9, 3.7, -2.7 }, Kolo = { "Drzwi", 2.9, 0, -0.9 } },
		},
		kosmos = {
			cz = { Dol = { "r_kosmos_Dol", 0.008, -1.83, 0, 7.268, 3.54, 7.275 }, Gora = { "r_kosmos_Gora", 0.008, 1.83, 0, 7.268, 3.54, 7.275 }, Rdzen = { "r_kosmos_Rdzen", 0, 0, 0, 3.4, 3.4, 3.348 }, Pierscien = { "r_kosmos_Pierscien", -0.299, 0, 0, 11.558, 1.7, 10.99 } },
			kosci = { Dol = { "", -0, 3.9, -0 }, Gora = { "", -0, 3.9, -0 }, Rdzen = { "", -0, 3.9, -0 }, Pierscien = { "", -0, 3.9, -0 } },
		},
		spoon = {
			cz = { Rzecz = { "r_spoon_Rzecz", 0.009, -0, -0.025, 1.664, 6.2, 0.74 } },
			kosci = {},
		},
		slipper = {
			cz = { Rzecz = { "r_slipper_Rzecz", 0.009, 0.175, 0, 2.462, 2.11, 4.2 } },
			kosci = {},
		},
		duck = {
			cz = { Rzecz = { "r_duck_Rzecz", 0.004, 0.4, -0.061, 3.822, 4.2, 5.248 } },
			kosci = {},
		},
		fish = {
			cz = { Rzecz = { "r_fish_Rzecz", 0.556, -0.65, 0, 3.138, 8.2, 1.013 } },
			kosci = {},
		},
		laserek = {
			cz = { Rzecz = { "r_laserek_Rzecz", 0, 0.19, -0.045, 1.103, 5.38, 1.21 } },
			kosci = {},
		},
		opener = {
			cz = { Rzecz = { "r_opener_Rzecz", -0.132, -0.37, -0.61, 2.964, 7.42, 1.72 } },
			kosci = {},
		},
		dot = {
			cz = { Rzecz = { "r_dot_Rzecz", 0, 0, 0, 1.5, 1.5, 1.5 } },
			kosci = {},
		},
		p_woda = {
			cz = { Rzecz = { "r_p_woda_Rzecz", 0.011, 0.36, 0, 1.051, 1.82, 1.062 } },
		},
		p_tost = {
			cz = { Rzecz = { "r_p_tost_Rzecz", 0, 0, 0, 3, 2.8, 0.7 } },
		},
		p_ogorek = {
			cz = { Rzecz = { "r_p_ogorek_Rzecz", -0.001, 0.075, 0.01, 1.587, 4.15, 1.576 } },
		},
		p_klebek = {
			cz = { Rzecz = { "r_p_klebek_Rzecz", -0.015, -0.004, 0.005, 1.47, 1.492, 1.481 } },
		},
		p_samolot = {
			cz = { Rzecz = { "r_p_samolot_Rzecz", 0, -0.104, -0.193, 1.554, 0.582, 1.785 } },
		},
		p_magia = {
			cz = { Rzecz = { "r_p_magia_Rzecz", -0.014, 0, 0, 1.931, 1.032, 1.685 } },
		},
		p_kurz = {
			cz = { Rzecz = { "r_p_kurz_Rzecz", 0.069, 0.02, 0.011, 2.571, 2.55, 2.684 } },
		},
		ryba = {
			cz = { Rzecz = { "r_ryba_Rzecz", -0.179, 0.114, 0, 2.006, 1.529, 0.656 } },
		},
		kapcie_gwiazda = {
			cz = { Rzecz = { "r_kapcie_gwiazda_Rzecz", 0, 0.1, 0, 2.146, 2.041, 0.36 } },
		},
		skorka = {
			cz = { Rzecz = { "r_skorka_Rzecz", 0, 0.326, 0, 3.043, 0.528, 3.043 } },
		},
		fala = {
			cz = { Rzecz = { "r_fala_Rzecz", 0, 0, -0.001, 1.999, 0.04, 1.997 } },
		},
		stozek = {
			cz = { Rzecz = { "r_stozek_Rzecz", 0, 0.5, 0, 2, 1, 2 } },
		},
		korona = {
			cz = { Rzecz = { "r_korona_Rzecz", 0, 0.31, -0, 1.797, 1.18, 2 } },
		},
	},
	kuchnia = {
		sciana = {
			cz = { Rzecz = { "u_sciana_Rzecz", 0, 43, 11.023, 64.2, 87, 66.954 } },
			kosci = {},
		},
		gorna = {
			cz = { Rzecz = { "u_gorna_Rzecz", 0, 29.35, 11.037, 65, 58.7, 30.927 } },
			kosci = {},
		},
		okno = {
			cz = { Rzecz = { "u_okno_Rzecz", 0.059, 43, -4.55, 191.731, 130, 15.7 } },
			kosci = {},
		},
		polka = {
			cz = { Rzecz = { "u_polka_Rzecz", 0, 6.228, 0, 110, 38.945, 20 } },
			kosci = {},
		},
		zegar = {
			cz = { Rzecz = { "u_zegar_Rzecz", 0, 1.339, -1.18, 32.15, 34.677, 6.361 } },
			kosci = {},
		},
		lodowka = {
			cz = { Rzecz = { "u_lodowka_Rzecz", 0, 93, 30.75, 96, 186, 78.5 } },
			kosci = {},
		},
		piekarnik = {
			cz = { Rzecz = { "u_piekarnik_Rzecz", 0, 63.5, 20, 100, 121, 82 } },
			kosci = {},
		},
		stol = {
			cz = { Rzecz = { "u_stol_Rzecz", 0, 69.65, 0, 230, 139.3, 79 } },
			kosci = {},
		},
		krzeslo = {
			cz = { Rzecz = { "u_krzeslo_Rzecz", 0, 58, 0, 46, 116, 44 } },
			kosci = {},
		},
		linijka = {
			cz = { Rzecz = { "u_linijka_Rzecz", 0, 0.785, 0, 2.4, 1.57, 38.6 } },
			kosci = {},
		},
		olowek = {
			cz = { Rzecz = { "u_olowek_Rzecz", 0, 1.013, -0.525, 2.442, 2.405, 38.55 } },
			kosci = {},
		},
		lyzka = {
			cz = { Rzecz = { "u_lyzka_Rzecz", 0.039, 1.05, -0.728, 5.241, 2.1, 37.055 } },
			kosci = {},
		},
		slomka = {
			cz = { Rzecz = { "u_slomka_Rzecz", 0, 0.95, 0, 1.9, 1.9, 38.4 } },
			kosci = {},
		},
		puszka_psia = {
			cz = { Rzecz = { "u_puszka_psia_Rzecz", 0, 5.39, -0.16, 8.4, 10.581, 8.72 } },
			kosci = {},
		},
		platki = {
			cz = { Rzecz = { "u_platki_Rzecz", 0, 7, -0.394, 9, 14, 4.787 } },
			kosci = {},
		},
		mleko = {
			cz = { Rzecz = { "u_mleko_Rzecz", 0, 7.6, -0.036, 6.6, 15.2, 6.673 } },
			kosci = {},
		},
		klebek = {
			cz = { Rzecz = { "u_klebek_Rzecz", -2.789, 4.4, -2.395, 14.541, 9, 13.73 } },
			kosci = {},
		},
		klebek2 = {
			cz = { Rzecz = { "u_klebek2_Rzecz", 2.522, 3.4, -1.47, 11.822, 7, 9.883 } },
			kosci = {},
		},
		myszka = {
			cz = { Rzecz = { "u_myszka_Rzecz", 0.007, 2.8, 3.665, 6.551, 5.6, 17.186 } },
			kosci = {},
		},
		kubek = {
			cz = { Rzecz = { "u_kubek_Rzecz", -1.659, 4.3, -0.132, 11.882, 8.6, 8.717 } },
			kosci = {},
		},
		miska = {
			cz = { Rzecz = { "u_miska_Rzecz", 0, 2.868, 0, 16.8, 5.736, 16.8 } },
			kosci = {},
		},
		ciastka = {
			cz = { Rzecz = { "u_ciastka_Rzecz", -2.277, 3.4, -0.05, 13.153, 7.308, 8.299 } },
			kosci = {},
		},
		ser = {
			cz = { Rzecz = { "u_ser_Rzecz", 0.375, 3.175, 0, 12.749, 6.35, 6.989 } },
			kosci = {},
		},
		osc = {
			cz = { Rzecz = { "u_osc_Rzecz", 0, 0.75, -0.3, 4.88, 1.5, 16.6 } },
			kosci = {},
		},
		jablko = {
			cz = { Rzecz = { "u_jablko_Rzecz", 0, 4.571, -0.048, 8.752, 8.943, 8.704 } },
			kosci = {},
		},
		szczotka = {
			cz = { Rzecz = { "u_szczotka_Rzecz", 0, 3.44, -8.061, 4, 6.48, 27.122 } },
			kosci = {},
		},
		nakretki = {
			cz = { Rzecz = { "u_nakretki_Rzecz", -0.7, 2, -1.184, 11.3, 4.314, 6.368 } },
			kosci = {},
		},
		dywan = {
			cz = { Rzecz = { "u_dywan_Rzecz", 0, 0.3, 0, 37.8, 0.6, 37.8 } },
			kosci = {},
		},
		poduszka = {
			cz = { Rzecz = { "u_poduszka_Rzecz", 0, 1.15, 0, 10.1, 2.3, 8.436 } },
			kosci = {},
		},
		podest = {
			cz = { Rzecz = { "u_podest_Rzecz", -0.011, 1.038, -0.009, 15.179, 2.075, 15.181 } },
			kosci = {},
		},
		brama = {
			cz = { Rzecz = { "u_brama_Rzecz", 0, 13.1, 0, 42.8, 26.2, 6.8 } },
			kosci = {},
		},
		tablica = {
			cz = { Rzecz = { "u_tablica_Rzecz", 0, 13.063, 0.933, 26, 26.113, 3.665 } },
			kosci = {},
		},
		kopiec = {
			cz = { Rzecz = { "u_kopiec_Rzecz", -0.178, 0.926, 0.172, 12.114, 5.652, 11.373 } },
			kosci = {},
		},
	},
}
