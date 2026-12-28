#!/usr/bin/env python3
"""Read-only screen-space contour diagnostic (standard library).

Analyze projected analytic circles for budget planning, or compare separately
measured/traced 2D reference and actual-candidate contour polylines. No rendering,
registration, visibility or image-to-geometry inference is attempted. PASS below
means only the declared screen metric was met; it is not reference fidelity.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path


def number(x, name, positive=False):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) or (positive and x <= 0):
        raise ValueError(f'{name} must be a finite' + (' positive' if positive else '') + ' number')
    return float(x)


def vector(x, dim, name):
    if not isinstance(x, list) or len(x) != dim:
        raise ValueError(f'{name} requires {dim} coordinates')
    return tuple(number(v, name) for v in x)


def add(a,b): return tuple(x+y for x,y in zip(a,b))
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def mul(a,k): return tuple(x*k for x in a)
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def norm(a): return math.sqrt(dot(a,a))
def unit(a):
    n = norm(a)
    if n < 1e-12: raise ValueError('zero-length basis axis')
    return mul(a,1/n)
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])


def distance_segment(p,a,b):
    v = sub(b,a)
    d = dot(v,v)
    if not d: return norm(sub(p,a))
    q = max(0., min(1., dot(sub(p,a),v)/d))
    return norm(sub(p, add(a,mul(v,q))))


def segments(points, closed):
    if not isinstance(points, list) or len(points) < (3 if closed else 2):
        raise ValueError('insufficient contour points')
    v = [vector(p,2,'contour coordinate') for p in points]
    if closed and v[0] != v[-1]: v.append(v[0])
    edges = [(a,b) for a,b in zip(v,v[1:]) if a != b]
    if len(edges) < (3 if closed else 1): raise ValueError('degenerate contour')
    return v,edges


def sample(edges, spacing, other_count):
    ns = [max(1,math.ceil(norm(sub(b,a))/spacing)) for a,b in edges]
    count = sum(n+1 for n in ns)
    if count > 100_000 or count*other_count > 8_000_000:
        raise ValueError('too many contour comparisons: use a smaller relevant ROI or coarser declared spacing')
    return (add(a,mul(sub(b,a),k/n)) for (a,b),n in zip(edges,ns) for k in range(n+1))


def distance_stats(source, target, spacing):
    d = sorted(min(distance_segment(p,a,b) for a,b in target) for p in sample(source,spacing,len(target)))
    return {'samples':len(d),'p95_px':round(d[math.ceil(.95*len(d))-1],6),'sample_max_px':d[-1]}


def in_frame(points,w,h): return all(0 <= p[0] <= w and 0 <= p[1] <= h for p in points)


def compare(check,w,h,tolerance):
    closed = check.get('closed')
    if type(closed) is not bool: raise ValueError('closed must be boolean')
    spacing = number(check.get('sample_spacing_px',.25),'sample_spacing_px',True)
    rv,re = segments(check['reference_xy'],closed)
    cv,ce = segments(check['candidate_xy'],closed)
    if not in_frame(rv+cv,w,h):
        return {'status':'NOT RUN','reason':'clipped or outside frame: use an agreed visible ROI'}
    a,b = distance_stats(re,ce,spacing),distance_stats(ce,re,spacing)
    maximum = max(a['sample_max_px'],b['sample_max_px'])
    # Distance-to-polyline is 1-Lipschitz. Samples include segment endpoints and
    # are <= spacing apart, bounding the continuous polyline max by max+spacing/2.
    upper = maximum+spacing/2
    status = ('NOT RUN' if tolerance is None else 'FAIL' if maximum > tolerance else
              'PASS' if upper <= tolerance else 'NOT RUN')
    reason = ('tolerance not declared' if tolerance is None else
              'measured contour deviation' if status != 'NOT RUN' else 'borderline: resample with finer spacing')
    return {'status':status,'reason':reason,'closed':closed,'sample_spacing_px':spacing,
            'reference_to_candidate':a,'candidate_to_reference':b,
            'sample_max_px':maximum,'continuous_polyline_upper_bound_px':upper}


def circle(check,w,h,tolerance):
    n = check['segments']
    if type(n) is not int or not 3 <= n <= 2048: raise ValueError('segments must be integer 3..2048')
    if check['kind'] == 'frontal_circle':
        rad = number(check['radius_px'],'radius_px',True)
        maximum = rad*(1-math.cos(math.pi/n))
        ang = None if tolerance is None else math.acos(max(-1.,1-min(tolerance/rad,2.)))
        minimum = None if ang is None or ang == 0 else max(3,math.ceil(math.pi/ang))
        return {'status':'ESTIMATE','reason':'ideal frontal circle; not actual geometry',
                'segments':n,'radius_px':rad,'estimated_max_px':maximum,'estimated_min_segments':minimum,
                'within_declared_estimate':None if tolerance is None else maximum <= tolerance}
    camera = check['camera']
    eye = vector(camera['eye'],3,'eye'); target = vector(camera['target'],3,'target')
    forward = unit(sub(target,eye)); right = unit(cross(forward,vector(camera['up'],3,'up'))); up = unit(cross(right,forward))
    kind = camera['projection']
    if kind == 'perspective': fac = number(camera['focal_px'],'focal_px',True)
    elif kind == 'orthographic': fac = number(camera['pixels_per_unit'],'pixels_per_unit',True)
    else: raise ValueError('projection must be perspective or orthographic')
    cx = number(camera.get('principal_x_px',w/2),'principal_x_px')
    cy = number(camera.get('principal_y_px',h/2),'principal_y_px')
    c = vector(check['center'],3,'center'); u = unit(vector(check['u'],3,'u')); v = unit(vector(check['v'],3,'v'))
    if abs(dot(u,v)) > 1e-6: raise ValueError('circle basis u/v must be perpendicular')
    rad = number(check['radius'],'radius',True); start = math.radians(number(check.get('start_deg',0),'start_deg'))
    def project(p):
        q = sub(p,eye); d = dot(q,forward)
        if d <= 1e-9: raise ValueError('analytic point behind camera')
        s = fac/d if kind == 'perspective' else fac
        return (cx+s*dot(q,right),cy-s*dot(q,up))
    def arc(t): return project(add(c,mul(add(mul(u,math.cos(t)),mul(v,math.sin(t))),rad)))
    mx = 0.; radius_px = 0.; center = project(c); points=[]
    for i in range(n):
        t=start+2*math.pi*i/n; step=2*math.pi/n; a,b=arc(t),arc(t+step)
        for k in range(65):
            p=arc(t+step*k/64); points.append(p); mx=max(mx,distance_segment(p,a,b)); radius_px=max(radius_px,norm(sub(p,center)))
    visible=in_frame(points,w,h)
    return {'status':'ESTIMATE','reason':'sampled projected analytic profile, not an extracted export contour',
            'segments':n,'samples_per_arc':65,'all_points_in_frame':visible,'max_radius_px':radius_px,'estimated_max_px':mx,
            'within_declared_estimate':None if tolerance is None or not visible else mx <= tolerance}


def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()


def evaluate(plan):
    if plan.get('schema') != 1: raise ValueError('schema 1 required')
    frame=plan['frame']; w=number(frame['width_px'],'width_px',True);h=number(frame['height_px'],'height_px',True)
    if not isinstance(plan['checks'],list) or not plan['checks']: raise ValueError('checks list required')
    rows=[]; ids=set()
    for row in plan['checks']:
        rid=row['id']; region=row['region']; view=row['view_id']; kind=row['kind']
        if not all(isinstance(s,str) and s.strip() for s in (rid,region,view)) or rid in ids:
            raise ValueError('unique id and nonempty region/view_id required')
        ids.add(rid); tolerance=row.get('tolerance_px')
        tolerance=None if tolerance is None else number(tolerance,'tolerance_px',True)
        if kind == 'paired_polylines':
            result=compare(row,w,h,tolerance)
        elif kind in ('frontal_circle','projected_circle'):
            result=circle(row,w,h,tolerance)
        else: raise ValueError('unsupported check kind')
        rows.append({'id':rid,'region':region,'view_id':view,'kind':kind,'tolerance_px':tolerance,**result})
    return {'schema':1,'scope':'provided contours/analytic profiles at declared frame; no visual-truth, UV, occlusion or export projection verification','frame':frame,'checks':rows}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('plan',type=Path);p.add_argument('--asset',type=Path,help='bind result to current asset bytes; does not extract contours');p.add_argument('--output',type=Path)
    a=p.parse_args()
    try:
        rep=evaluate(json.loads(a.plan.read_text(encoding='utf-8-sig')))
        rep['input_sha256']=digest(a.plan);rep['artifact_sha256']=digest(a.asset) if a.asset else None
        data=json.dumps(rep,ensure_ascii=False,indent=2,allow_nan=False)+'\n'
        if a.output:
            if a.output.resolve() in {a.plan.resolve(),a.asset.resolve() if a.asset else None}:raise ValueError('output cannot overwrite plan or asset')
            a.output.write_text(data,encoding='utf-8')
        else: print(data,end='')
        return 2 if any(x['status']=='FAIL' for x in rep['checks']) else 3 if any(x['status']=='NOT RUN' for x in rep['checks']) else 0
    except (ValueError,TypeError,KeyError,OSError) as exc:
        p.exit(4,f'contour_screen: {exc}\n')

if __name__ == '__main__': raise SystemExit(main())
