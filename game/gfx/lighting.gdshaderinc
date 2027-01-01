// Light transport shared by fish and reef surfaces. Caustics affect direct
// sunlight only. In particular, light blocked by a reef stays blocked.
void light(){
	float nl=dot(NORMAL,LIGHT);
	float nh=clamp(dot(NORMAL,normalize(LIGHT+VIEW)),0.,1.);
	float wrap=0.09;
	float lambert=clamp((nl+wrap)/(1.+wrap),0.,1.);
	vec3 energy=LIGHT_COLOR*(ATTENUATION/PI);
	if (LIGHT_IS_DIRECTIONAL) {
		energy*=incident;
	}
	// Forward+ multiplies the accumulated diffuse radiance by ALBEDO at resolve.
	DIFFUSE_LIGHT+=energy*lambert;
	float gloss=mix(170.,8.,ROUGHNESS*ROUGHNESS);
	vec3 f=mix(vec3(.024), vec3(.15),pow(1.-max(dot(VIEW,NORMAL),0.),4.));
	SPECULAR_LIGHT+=energy*f*(gloss+2.)*.125*pow(nh,gloss)*lambert;
}
