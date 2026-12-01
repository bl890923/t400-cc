checkMode(1);

// 窗口尺寸变化时防抖重新判断，避免拖动窗口过程中频繁跳转
var __modeResizeTimer = null;
window.addEventListener('resize', function () {
	clearTimeout(__modeResizeTimer);
	__modeResizeTimer = setTimeout(function () {
		checkMode(1);
	}, 250);
});

function checkMode(openWap){
	var htmlFileUrl = window.location.pathname;
	var search = window.location.search || '';
	var hash = window.location.hash || '';
	var isWap = checkWap();
	var target = '';

	if(isWap && openWap){
		if(!isMobilePath(htmlFileUrl)){
			target = '/mobile' + htmlFileUrl + search + hash;
		}
	}

	if(!isWap){ // 非移动设备访问手机路径，一律转PC地址
		if(isMobilePath(htmlFileUrl)){
			var pcPath = htmlFileUrl.replace(/^\/mobile(?=\/|$)/, '');
			if(pcPath === ''){
				pcPath = '/';
			}
			target = pcPath + search + hash;
		}
	}

	if(target && target !== htmlFileUrl + search + hash){
		window.location.replace(target);
	}
}

function checkWap(){
	return checkMobileUA() || checkNarrowScreen();
}

function checkMobileUA(){
	var userAgentInfo = navigator.userAgent;
	var Agents = new Array("Android", "iPhone", "SymbianOS", "Windows Phone", "iPad", "iPod");
	var flag = false;
	for (var i = 0; i < Agents.length; i++) {
		if (userAgentInfo.indexOf(Agents[i]) > -1) {
			flag = true;
			break;
		}
	}
	return flag;
}

function checkNarrowScreen(){
	// 与 CSS 媒体查询保持一致：宽度 <= 768px 视为移动端
	if(window.matchMedia){
		return window.matchMedia('(max-width: 768px)').matches;
	}
	return (window.innerWidth || document.documentElement.clientWidth || 0) <= 768;
}

function isMobilePath(pathname){
	// 只匹配站点根目录下的 /mobile，避免普通目录中出现 mobile 时被误判
	return /^\/mobile(?=\/|$)/.test(pathname);
}
